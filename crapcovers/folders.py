"""Lazy folder inventory and subtree selection, without reading music tags."""
import os
import stat
from pathlib import Path, PurePosixPath

from .tags import EXTENSIONS, UnsafeFile


def is_link(info):
    # os.walk(followlinks=False) alone still follows Windows junctions.
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, 'st_file_attributes', 0) & 0x400)


def root_folder(folder):
    if not isinstance(folder, str) or not folder or '\0' in folder:
        raise UnsafeFile('Enter a folder path on this computer.')
    try:
        root = Path(folder).expanduser().resolve(strict=True)
        if not root.is_dir():
            raise OSError('Not a directory.')
        return root
    except OSError:
        raise UnsafeFile('Folder does not exist or is not readable.')


def relative_parts(path):
    if not isinstance(path, str) or '\0' in path:
        raise UnsafeFile('Invalid relative folder path.')
    if not path:
        return ()
    relative = PurePosixPath(path)
    if (relative.is_absolute() or not relative.parts or '..' in relative.parts
            or str(relative) != path or any(Path(part).name != part for part in relative.parts)):
        raise UnsafeFile('Folder selection must stay within the chosen root.')
    return relative.parts


def child_folder(root, relative):
    current = root
    for part in relative_parts(relative):
        current = current / part
        # A component can be a drive or rooted path on Windows even when the
        # wire format is POSIX-relative. Check the native path boundary too.
        try:
            current.relative_to(root)
        except ValueError:
            raise UnsafeFile('Folder selection must stay within the chosen root.')
        info = current.lstat()
        if is_link(info) or not stat.S_ISDIR(info.st_mode):
            raise UnsafeFile('Linked folders and Windows junctions are skipped.')
    return current


def folder_page(folder, path='', offset=0, limit=250):
    root = root_folder(folder)
    current = child_folder(root, path)
    offset, limit = max(0, int(offset)), min(1000, max(1, int(limit)))
    folders, warnings, files = [], [], 0
    try:
        with os.scandir(str(current)) as entries:
            for entry in entries:
                try:
                    info = entry.stat(follow_symlinks=False)
                    if is_link(info):
                        warnings.append('Skipped linked entry: ' + entry.name)
                    elif stat.S_ISDIR(info.st_mode):
                        folders.append({'name': entry.name, 'path': '/'.join(filter(None, (path, entry.name)))})
                    elif stat.S_ISREG(info.st_mode) and Path(entry.name).suffix.lower() in EXTENSIONS:
                        files += 1
                except OSError as exc:
                    warnings.append(str(exc))
    except OSError as exc:
        raise UnsafeFile('Cannot read this folder: ' + str(exc))
    folders.sort(key=lambda item: (item['name'].casefold(), item['name']))
    return {'root': str(root), 'path': path, 'name': current.name or str(current),
            'direct_files': files, 'folders': folders[offset:offset+limit],
            'total_folders': len(folders), 'offset': offset,
            'has_more': offset + limit < len(folders), 'warnings': warnings}


class FolderSelection:
    """Inherited include/exclude rules work even for unopened tree branches."""
    def __init__(self, root, rules):
        if not isinstance(rules, list) or not rules or len(rules) > 10000:
            raise UnsafeFile('Choose at least one folder branch.')
        self.rules, self.ancestors = {}, set()
        for rule in rules:
            if not isinstance(rule, dict) or not isinstance(rule.get('included'), bool):
                raise UnsafeFile('Invalid folder selection rule.')
            relative = rule.get('path')
            parts = relative_parts(relative)
            if relative in self.rules:
                raise UnsafeFile('Duplicate folder selection rule.')
            # Validate all rules before replacing the loaded collection.
            child_folder(root, relative)
            self.rules[relative] = rule['included']
            if rule['included']:
                self.ancestors.update('/'.join(parts[:i]) for i in range(len(parts)))
        if not any(self.rules.values()):
            raise UnsafeFile('Choose at least one folder branch.')

    def includes(self, relative):
        while relative not in self.rules:
            if not relative:
                return False
            relative = relative.rpartition('/')[0]
        return self.rules[relative]

    def visit(self, relative):
        return self.includes(relative) or relative in self.ancestors


def selected_files(root, selection, warnings):
    def failed(exc):
        warnings.append(str(exc))
    for current, directories, names in os.walk(str(root), followlinks=False, onerror=failed):
        current = Path(current)
        relative = current.relative_to(root).as_posix() if current != root else ''
        keep = []
        for name in sorted(directories, key=str.casefold):
            child = current / name
            try:
                if is_link(child.lstat()):
                    warnings.append('Skipped linked folder: ' + str(child))
                elif selection is None or selection.visit('/'.join(filter(None, (relative, name)))):
                    keep.append(name)
            except OSError as exc:
                warnings.append(str(exc))
        directories[:] = keep
        if selection is None or selection.includes(relative):
            for name in sorted(names, key=str.casefold):
                if Path(name).suffix.lower() in EXTENSIONS:
                    yield current / name
