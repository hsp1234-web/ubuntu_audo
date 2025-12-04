#!/usr/bin/env python3
import subprocess
import json
import os

def run_gsettings(args):
    try:
        result = subprocess.run(
            ['gsettings'] + args, 
            capture_output=True, 
            text=True, 
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Error running gsettings: {e}")
        return None

def setup_shortcut():
    name = "語音輸入啟動"
    command = "/home/sp/AUDO_INPUT/ubuntu_voice_input/start.sh"
    binding = "<Control><Alt>h"
    
    # 1. Get current custom keybindings
    schema = "org.gnome.settings-daemon.plugins.media-keys"
    key = "custom-keybindings"
    
    current_list_str = run_gsettings(['get', schema, key])
    if not current_list_str:
        current_list_str = "[]"
    
    # Parse the list string (it's in GVariant format, usually like "['/path/to/1', '/path/to/2']")
    # We'll do a simple string manipulation or use eval if safe (GVariant is close to Python list)
    # But be careful.
    try:
        # GVariant string format: "['/org/...', '/org/...']" or "@as []"
        if current_list_str.startswith("@as"):
            current_list = []
        else:
            current_list = eval(current_list_str)
    except:
        print(f"Failed to parse current bindings: {current_list_str}")
        return

    # 2. Find a new path
    base_path = "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom"
    index = 0
    while True:
        new_path = f"{base_path}{index}/"
        if new_path not in current_list:
            break
        index += 1
    
    print(f"Creating new keybinding at {new_path}")
    
    # 3. Set properties for the new keybinding
    # We need to use the relocatable schema mechanism
    custom_schema = "org.gnome.settings-daemon.plugins.media-keys.custom-keybinding"
    
    subprocess.run(['gsettings', 'set', custom_schema + ':' + new_path, 'name', name], check=True)
    subprocess.run(['gsettings', 'set', custom_schema + ':' + new_path, 'command', command], check=True)
    subprocess.run(['gsettings', 'set', custom_schema + ':' + new_path, 'binding', binding], check=True)
    
    # 4. Add to the list
    current_list.append(new_path)
    new_list_str = str(current_list).replace("'", "\"") # gsettings expects double quotes usually? actually single quotes are fine in python str representation but gsettings might want specific format.
    # Let's try to format it exactly as gsettings expects.
    # Usually "['path1', 'path2']"
    
    subprocess.run(['gsettings', 'set', schema, key, str(current_list)], check=True)
    
    print(f"✅ Shortcut set: {binding} -> {command}")

if __name__ == "__main__":
    setup_shortcut()
