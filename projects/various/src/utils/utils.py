"""Module utils."""
__author__ = 'Joan A. Pinol  (japinol)'

import os
import shutil


def print_test_result(result, expected):
    failed = result != expected
    print(f"Res: {'FAILED' if failed else 'OK'} : "
          f"\n\t> {result}"
          f"\n\t> {expected}")
    return 1 if failed else 0


def pretty_dict_print(d, indent=0):
    for key, value in d.items():
        print('\t' * indent, f"{str(key):22}", '-->', end='')
        if isinstance(value, dict):
            print('')
            pretty_dict_print(value, indent + 1)
        else:
            print('\t' * (indent + 1), '{:>10}'.format(str(value)))


def pretty_dict_to_string(
        d, indent=0, with_last_new_line=False,
        res='', first_time=True
    ):
    for key, value in d.items():
        res = '%s%s%s%s' % (res, '\t' * indent, f"{str(key):28}", '-->')
        if isinstance(value, dict):
            res = '%s\n' % res
            res = '%s%s' % (res, pretty_dict_to_string(
                value, indent + 1, res='', first_time=False))
        else:
            res = '{}{}{:>10}\n'.format(res, '\t' * (indent + 1), str(value))
    if first_time and not with_last_new_line:
        res = res[:-1]
    return res


def get_image_file_names_in_dir(dir_path):
    accepted_extensions = (
        '.jpg', '.jpeg', '.png', '.bmp',
        '.tif', '.tiff', '.gif', '.webp',
        )

    try:
        with os.scandir(dir_path) as entries:
            return [
                entry.name
                for entry in entries
                if entry.is_file()
                and entry.name.lower().endswith(accepted_extensions)
                ]

    except OSError as e:
        print("Warning: Cannot access directory '%s': %s", dir_path, e)
        return []


def copy_file(src, dst, follow_symlinks=False):
    try:
        shutil.copy(src, dst, follow_symlinks=follow_symlinks)
    except Exception as e:
        e.add_note(f"ERROR: Cannot copy file: {e}")
        raise


def copy_directory(src, dst, dirs_exist_ok=False):
    try:
        shutil.copytree(src, dst, dirs_exist_ok=dirs_exist_ok)
    except Exception as e:
        e.add_note(f"ERROR: Cannot copy directory tree: {e}")
        raise


def delete_directory(src):
    if not os.path.isdir(src):
        return

    try:
        shutil.rmtree(src)
    except Exception as e:
        e.add_note(f"ERROR: Cannot delete directory tree: {e}")
        raise
