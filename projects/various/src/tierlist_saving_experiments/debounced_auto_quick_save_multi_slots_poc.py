"""Module debounced_auto_quick_save_multi_slots_poc."""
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

os.makedirs(SAVE_DIR, exist_ok=True)
os.makedirs(BACKUP_DIR, exist_ok=True)

AUTOSAVE_EVENT = pg.event.custom_type()
SAVE_DELAY_MS = 3000  # 3 secs debounce after last edit
MAX_WAIT_MS = 20000  # 20 secs max-wait cap during continuous edits

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 900
SCREEN_SIZE = SCREEN_WIDTH, SCREEN_HEIGHT

SLOTS = ['slot_1', 'slot_2', 'slot_3']

# --- Default Small Tier List Data ---
DEFAULT_DATA = {
    'title': "Games Tier List",
    'tiers': {
        'S': ["Portal 2", "Hades"],
        'A': ["Vampyr"],
        'B': ["Terraria"],
        },
    }


# --- Slot Path Helpers ---
def get_slot_paths(slot_name):
    save_file = os.path.join(SAVE_DIR, f'{slot_name}.json')
    backup_file = os.path.join(BACKUP_DIR, f'{slot_name}_backup.json')
    return save_file, backup_file


# --- Save, Backup & Restore Logic ---
def load_json_safe(filepath):
    if not os.path.exists(filepath) or os.path.getsize(filepath) == 0:
        return None
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return None


def safe_save_with_backup(slot_name, data):
    save_file, backup_file = get_slot_paths(slot_name)

    # 1. Validate existing save before copying it to backup
    if load_json_safe(save_file) is not None:
        shutil.copy(save_file, backup_file)

    # 2. Write to a temporary file first
    temp_path = f'{save_file}.tmp'
    with open(temp_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
        f.flush()
        os.fsync(f.fileno())

    # 3. Atomically replace the main save file
    os.replace(temp_path, save_file)


def load_slot_data(slot_name):
    save_file, _ = get_slot_paths(slot_name)
    saved = load_json_safe(save_file)
    if saved is not None:
        return saved

    # Create a fresh copy with slot-specific title if no save exists yet
    fresh_data = copy.deepcopy(DEFAULT_DATA)
    fresh_data['title'] = f"Tier List ({slot_name.replace('_', ' ').title()})"
    return fresh_data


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

# Active slot state
current_slot = SLOTS[0]
tier_data = load_slot_data(current_slot)
has_unsaved_changes = False
first_unsaved_edit_ms = None
status_text = f"Loaded {current_slot}"


def mark_dirty_and_schedule_save():
    global has_unsaved_changes, first_unsaved_edit_ms, status_text

    now = pg.time.get_ticks()
    if not has_unsaved_changes:
        has_unsaved_changes = True
        first_unsaved_edit_ms = now

    elapsed_since_first_edit = now - first_unsaved_edit_ms
    remaining_until_cap = MAX_WAIT_MS - elapsed_since_first_edit

    if remaining_until_cap <= 0:
        # Hit the 20s max-wait cap: save right now
        pg.time.set_timer(AUTOSAVE_EVENT, 0)
        commit_save("Force-saved (20s max-wait cap reached)!")
    else:
        # Schedule for 3s, or sooner if the 20s cap is about to expire
        next_delay = min(SAVE_DELAY_MS, remaining_until_cap)
        pg.time.set_timer(AUTOSAVE_EVENT, next_delay, loops=1)
        status_text = f"Unsaved changes in {current_slot}..."


def commit_save(message=None):
    global has_unsaved_changes, first_unsaved_edit_ms, status_text

    if has_unsaved_changes:
        safe_save_with_backup(current_slot, tier_data)
        has_unsaved_changes = False
        first_unsaved_edit_ms = None
        status_text = message or f"Auto-saved {current_slot} (with backup)!"


def switch_slot(new_slot):
    global current_slot, tier_data, has_unsaved_changes, first_unsaved_edit_ms, \
        status_text

    if new_slot == current_slot:
        return

    # Flush any pending edits in the outgoing slot before switching
    pg.time.set_timer(AUTOSAVE_EVENT, 0)
    commit_save()

    current_slot = new_slot
    tier_data = load_slot_data(current_slot)
    has_unsaved_changes = False
    first_unsaved_edit_ms = None
    status_text = f"Switched to {current_slot}"


# --- UI Elements ---
dropdown_slot = pgui.elements.UIDropDownMenu(
    options_list=SLOTS,
    starting_option=current_slot,
    relative_rect=pg.Rect((20, 20), (140, 40)),
    manager=manager,
    )

btn_move_item = pgui.elements.UIButton(
    relative_rect=pg.Rect((175, 20), (220, 40)),
    text="Move 'Hades' S <-> A",
    manager=manager,
    )

btn_restore = pgui.elements.UIButton(
    relative_rect=pg.Rect((410, 20), (190, 40)),
    text="Restore Slot Backup",
    manager=manager,
    )

# --- Main Loop ---
running = True
while running:
    time_delta = clock.tick(60) / 1000.0

    for event in pg.event.get():
        if event.type == pg.QUIT \
                or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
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
        elif event.type == pgui.UI_DROP_DOWN_MENU_CHANGED:
            if event.ui_element == dropdown_slot:
                switch_slot(event.text)
        elif event.type == pgui.UI_BUTTON_PRESSED:
            if event.ui_element == btn_move_item:
                if 'Hades' in tier_data['tiers']['S']:
                    tier_data['tiers']['S'].remove('Hades')
                    tier_data['tiers']['A'].append('Hades')
                else:
                    tier_data['tiers']['A'].remove('Hades')
                    tier_data['tiers']['S'].append('Hades')

                mark_dirty_and_schedule_save()

            elif event.ui_element == btn_restore:
                pg.time.set_timer(AUTOSAVE_EVENT, 0)
                _, backup_file = get_slot_paths(current_slot)
                restored = load_json_safe(backup_file)
                if restored:
                    tier_data = restored
                    safe_save_with_backup(current_slot, tier_data)
                    has_unsaved_changes = False
                    first_unsaved_edit_ms = None
                    status_text = f"Restored backup for {current_slot}!"
                else:
                    status_text = f"No valid backup for {current_slot}."

        elif event.type == AUTOSAVE_EVENT:
            commit_save()

        manager.process_events(event)

    manager.update(time_delta)

    # --- Render ---
    window.fill((2, 2, 5))
    manager.draw_ui(window)

    # Draw slot title & tier list state
    title_surf = font.render(
        tier_data['title'], True, (220, 220, 10)
        )
    window.blit(title_surf, (25, 80))

    y_offset = 120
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
