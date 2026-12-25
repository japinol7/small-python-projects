"""Module debounced_auto_quick_save_poc_v2."""
__author__ = 'Joan A. Pinol  (japinol)'

import copy
import json
import os
import shutil

import pygame as pg
import pygame_gui as pgui

# --- Configuration & Paths ---
SAVE_DIR = 'saves'
BACKUP_DIR = os.path.join(SAVE_DIR, 'backups')
SAVE_FILE = os.path.join(SAVE_DIR, 'quicksave.json')
BACKUP_FILE = os.path.join(BACKUP_DIR, 'quicksave_backup.json')

os.makedirs(SAVE_DIR, exist_ok=True)
os.makedirs(BACKUP_DIR, exist_ok=True)

AUTOSAVE_EVENT = pg.event.custom_type()
SAVE_DELAY_MS = 3000  # 3 secs debounce after last edit
MAX_WAIT_MS = 20000  # 20 secs max-wait cap during continuous edits

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 900
SCREEN_SIZE = SCREEN_WIDTH, SCREEN_HEIGHT

# --- Default Small Tier List Data ---
DEFAULT_DATA = {
    'title': "Games Tier List",
    'tiers': {
        'S': ["Portal 2", "Hades"],
        'A': ["Vampyr"],
        'B': ["Terraria"],
        },
    }


# --- Save, Backup & Restore Logic ---
def load_json_safe(filepath):
    if not os.path.exists(filepath) or os.path.getsize(filepath) == 0:
        return None
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return None


def safe_save_with_backup(filepath, backup_path, data):
    # 1. Validate existing save before copying it to backup
    if load_json_safe(filepath) is not None:
        shutil.copy(filepath, backup_path)

    # 2. Write to a temporary file first
    temp_path = f'{filepath}.tmp'
    with open(temp_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
        f.flush()
        os.fsync(f.fileno())

    # 3. Atomically replace the main save file
    os.replace(temp_path, filepath)


# --- App Setup ---
pg.init()
full_screen_flags = pg.FULLSCREEN | pg.SCALED
normal_screen_flags = pg.SHOWN | pg.SCALED
is_full_screen = False
window = pg.display.set_mode(SCREEN_SIZE, normal_screen_flags)
pg.display.set_caption("Tier List Auto-Save Demo")
manager = pgui.UIManager(SCREEN_SIZE)
clock = pg.time.Clock()
font = pg.font.SysFont('arial', 20)

# Load existing save or fall back to a deep copy of default
tier_data = load_json_safe(SAVE_FILE) or copy.deepcopy(DEFAULT_DATA)
has_unsaved_changes = False
first_unsaved_edit_ms = None
status_text = "Ready"


def commit_save(message="Auto-saved (with backup)!"):
    global has_unsaved_changes, first_unsaved_edit_ms, status_text

    if has_unsaved_changes:
        safe_save_with_backup(SAVE_FILE, BACKUP_FILE, tier_data)
        has_unsaved_changes = False
        first_unsaved_edit_ms = None
        status_text = message


def mark_dirty_and_schedule_save():
    global has_unsaved_changes, first_unsaved_edit_ms, status_text

    now = pg.time.get_ticks()
    if not has_unsaved_changes:
        has_unsaved_changes = True
        first_unsaved_edit_ms = now

    elapsed_since_first_edit = now - first_unsaved_edit_ms
    remaining_until_cap = MAX_WAIT_MS - elapsed_since_first_edit

    if remaining_until_cap <= 0:
        # Hit the 20s max-wait cap: cancel timer and save immediately
        pg.time.set_timer(AUTOSAVE_EVENT, 0)
        commit_save("Force-saved (20s max-wait cap reached)!")
    else:
        # Schedule for 3s, or sooner if the 20s cap is about to expire
        next_delay = min(SAVE_DELAY_MS, remaining_until_cap)
        pg.time.set_timer(AUTOSAVE_EVENT, next_delay, loops=1)
        status_text = f"Unsaved changes... (saving in {next_delay / 1000:.1f}s)"


# --- UI Buttons (Simulating User Edits & Restore) ---
btn_move_item = pgui.elements.UIButton(
    relative_rect=pg.Rect((20, 20), (220, 40)),
    text="Move 'Hades' S <-> A",
    manager=manager,
    )

btn_restore = pgui.elements.UIButton(
    relative_rect=pg.Rect((260, 20), (180, 40)),
    text="Restore Backup",
    manager=manager,
    )

# --- Main Loop ---
running = True
while running:
    time_delta = clock.tick(60) / 1000.0

    for event in pg.event.get():
        if event.type == pg.QUIT \
                or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
            # Cancel pending timer and save immediately on exit if dirty
            pg.time.set_timer(AUTOSAVE_EVENT, 0)
            commit_save()
            running = False
        elif event.type == pg.KEYDOWN and event.key in (pg.K_KP_ENTER, pg.K_RETURN):
            if pg.key.get_mods() & pg.KMOD_LALT:
                is_full_screen = not is_full_screen
                if is_full_screen:
                    window = pg.display.set_mode(SCREEN_SIZE, full_screen_flags)
                else:
                    window = pg.display.set_mode(SCREEN_SIZE, normal_screen_flags)
        elif event.type == pgui.UI_BUTTON_PRESSED:
            if event.ui_element == btn_move_item:
                # Simulate modifying the tier list
                if 'Hades' in tier_data['tiers']['S']:
                    tier_data['tiers']['S'].remove('Hades')
                    tier_data['tiers']['A'].append('Hades')
                else:
                    tier_data['tiers']['A'].remove('Hades')
                    tier_data['tiers']['S'].append('Hades')

                mark_dirty_and_schedule_save()

            elif event.ui_element == btn_restore:
                # Cancel any pending save so it doesn't overwrite the restored state
                pg.time.set_timer(AUTOSAVE_EVENT, 0)
                restored = load_json_safe(BACKUP_FILE)
                if restored:
                    tier_data = restored
                    safe_save_with_backup(SAVE_FILE, BACKUP_FILE, tier_data)
                    has_unsaved_changes = False
                    first_unsaved_edit_ms = None
                    status_text = "Backup restored!"
                else:
                    status_text = "No valid backup found."

        elif event.type == AUTOSAVE_EVENT:
            commit_save()

        manager.process_events(event)

    manager.update(time_delta)

    # --- Render ---
    window.fill((2, 2, 5))
    manager.draw_ui(window)

    # Draw current tier list state
    y_offset = 90
    for tier, items in tier_data['tiers'].items():
        line = font.render(
            f"[{tier}] : {', '.join(items)}", True, (40, 220, 40),
            )
        window.blit(line, (25, y_offset))
        y_offset += 35

    # Draw status indicator at the bottom
    status_surf = font.render(
        f"Status: {status_text}", True, (90, 220, 90),
        )
    window.blit(status_surf, (25, 340))

    pg.display.flip()

pg.quit()
