# Import libraries
import shutil, os, ctypes, time, json, random, string
import tkinter as tk
from pathlib import Path
from datetime import datetime, timezone, timedelta

# Import own libraries 
import constants
from utils.checkbtn import CustomCheckbutton 

# helper functions
def GetColorFromVersionKey(version : str, colorKey : str):
    verMajor = version.split(".")[0]
    try:
        return constants.GUI_THEME_COLORS[constants.VERSION_NAMING_SCHEMES[verMajor]["NAME"]][colorKey]
    except:
        return "#ffffff"

# Global variables
root = tk.Tk()
top_frame = tk.Frame(root, bg=GetColorFromVersionKey(constants.CURRENT_VERSION, "HeaderBG"))
top_label = tk.Label(top_frame, text="ZOOLS", font=("Sitka Text", 30), bg=GetColorFromVersionKey(constants.CURRENT_VERSION, "HeaderBG"))
version_label = tk.Label(top_frame, font=("Sitka Text", 14), bg=GetColorFromVersionKey(constants.CURRENT_VERSION, "HeaderBG"))

paned_window = tk.PanedWindow(root, orient=tk.HORIZONTAL)
left_pane = tk.Frame(paned_window, width=200, relief=tk.SUNKEN, bg=GetColorFromVersionKey(constants.CURRENT_VERSION, "LeftPanelBG"))
left_label = tk.Label(left_pane, text="Connected Drives", font=("Sitka Heading Semibold", 20, "bold", "underline"), bg=GetColorFromVersionKey(constants.CURRENT_VERSION, "LeftPanelBG"))
drive_list_frame = tk.Frame(left_pane, bg=GetColorFromVersionKey(constants.CURRENT_VERSION, "LeftPanelBG"))
drive_label_list = []
bottom_frame = tk.Frame(left_pane, bg=GetColorFromVersionKey(constants.CURRENT_VERSION, "LeftPanelButtonBG"), height=100)

right_pane = tk.Frame(paned_window, width=400, relief=tk.SUNKEN)
blog_nav_frame = tk.Frame(right_pane)

previous_blog_button = tk.Button(blog_nav_frame, text="<-- Previous Version", padx=10, pady=10, font=("Sitka Heading Semibold", 15), bg=GetColorFromVersionKey(constants.CURRENT_VERSION, "MainPanelButton"))
current_blog_button = tk.Button(blog_nav_frame, text="Current Version", padx=10, pady=10, font=("Sitka Heading Semibold", 15), bg=GetColorFromVersionKey(constants.CURRENT_VERSION, "MainPanelButton"))
next_blog_button = tk.Button(blog_nav_frame, text="Next Version -->", padx=10, pady=10, font=("Sitka Heading Semibold", 15), bg=GetColorFromVersionKey(constants.CURRENT_VERSION, "MainPanelButton"))


text_frame = tk.Frame(right_pane)
scrollbar = tk.Scrollbar(text_frame)
text_box = tk.Text(text_frame, wrap="word", yscrollcommand=scrollbar.set, font=("Sitka Text", 11), padx=10, pady=10)

global_drive_info = []
drive_enablement = dict({})
currently_updating = False
current_blog_version = constants.CURRENT_VERSION


# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#   Performing Operations on Tools
# # # # # # # # # # # # # # # # # # # # 

def ModifyRats(drive_letter:str):
    if not constants.MODIFY_RAT_LIST:
        print("Modify rat list is disabled.")
        return 0

    rat_modification_count = 0
    for i in range(0, len(constants.RAT_PATHS)):
        current_rat_path = Path(drive_letter + ":" + constants.RAT_PATHS[i])

        if not constants.MODIFY_RAT_PATH[i]:
            print(f"Override: Don't add to RAT file at path '{current_rat_path}'")
            continue
        
        if current_rat_path.exists():
            with open(current_rat_path, 'r') as rat_list_file:
                existing_lines = set(rat_list_file.read().splitlines())

                new_lines = [
                    line for line in constants.NEW_RAT_LIST
                    if line.rstrip("\n") not in existing_lines
                ]

                if new_lines:
                    with open(current_rat_path, 'a') as rat_list_file:
                        rat_list_file.writelines(new_lines)
                    print(f"Successfully updated RAT list at {current_rat_path}")
                    rat_modification_count += 1
                else:
                    print(f"RAT list already contains the new entries.")
        else:
            print(f"There is no longer a RAT file at {current_rat_path}")
    return rat_modification_count

def RevertRats(drive_letter:str):
    rat_revert_count = 0
    lines_to_remove = {line.rstrip("\r\n") for line in constants.NEW_RAT_LIST}
    for i in range(0, len(constants.RAT_PATHS)):
        current_rat_path = Path(drive_letter + ":" + constants.RAT_PATHS[i])

        if not constants.MODIFY_RAT_PATH[i]:
            print(f"Override: Don't remove from RAT file at path '{current_rat_path}'")
            continue

        if not current_rat_path.exists():
            print(f"There is no longer a rat file at {current_rat_path}")
            continue
        
        with open(current_rat_path, 'r', newline="") as rat_list_file:
            existing_lines = rat_list_file.readlines()

        filtered_lines = [line for line in existing_lines if line.rstrip("\r\n") not in lines_to_remove]

        removed_count = len(existing_lines) - len(filtered_lines)

        if removed_count > 0:
            with open(current_rat_path, 'w', newline="") as rat_list_file:
                rat_list_file.writelines(filtered_lines)
            print(f"Reverted {removed_count} entries at {current_rat_path}")
            rat_revert_count += 1
        else:
            print(f"No entries to revert at {current_rat_path}")

    return rat_revert_count



def RemoveSerialScript(drive_letter:str):
    current_extras_path = Path(drive_letter + ":" + constants.EXTRAS_PATH)
    if current_extras_path.is_dir():
        if (current_extras_path / constants.GRAB_SERIALS_SCRIPT_NAME).is_file():
            try:
                Path(current_extras_path, constants.GRAB_SERIALS_SCRIPT_NAME).unlink()
                print(f"Successfully removed Grab Serial script on drive {drive_letter}.")
                return 1
            except:
                print(f"There was an error removing the Grab Serials script on drive {drive_letter}.")
        else:
            print(f"There is no Grab Serials file to remove on drive {drive_letter}.")
    else:
        print(f"There was an issue finding the extras directory on drive {drive_letter}.")
    return 0
            
def AddSerialScript(drive_letter:str):
    if not constants.ADD_SERIAL_SCRIPT:
        print("Adding serial script is disabled")
        return 0

    current_extras_path = Path(drive_letter + ":" + constants.EXTRAS_PATH)
    if current_extras_path.is_dir():
        source_file = os.getcwd() + "\\" + constants.SOURCE_TOOL_PATH + "\\" + constants.GRAB_SERIALS_SCRIPT_NAME
        if (current_extras_path / constants.GRAB_SERIALS_SCRIPT_NAME).is_file():
            shutil.copy2(source_file, current_extras_path)
            print(f"Re-copied Grab Serial script on drive letter {drive_letter}.")
        else:
            shutil.copy2(source_file, current_extras_path)
            print(f"Successfully added Grab Serial script on drive letter {drive_letter}.")
        return 1
    else:
        print(f"There was a problem accessing the extras folder on drive letter {drive_letter}.")
        return 0

def AddNoteTemplateScript(drive_letter : str):
    if not constants.ADD_NOTE_TEMPLATE_SCRIPT:
        print("Adding note template script is disabled")
        return 0

    extras_path = Path(drive_letter + ":" + constants.EXTRAS_PATH)
    notes_template_destination_path = Path(drive_letter + ":" + constants.ZOOLS_NOTE_TEMPLATE_PATH)
    notes_template_destination_path.mkdir(parents=True, exist_ok=True)
    if extras_path.is_dir():
        # move over bat script
        source_bat_file = os.getcwd() + "\\" + constants.SOURCE_TOOL_PATH + "\\" + constants.ZOOLS_NOTES_TEMPLATE_BAT_FILENAME
        source_ps1_file = os.getcwd() + "\\" + constants.SOURCE_TOOL_PATH + "\\" + constants.ZOOLS_NOTES_TEMPLATE_PS1_FILENAME
        source_template_file = os.getcwd() + "\\" + constants.SOURCE_TOOL_PATH + "\\" + constants.ZOOLS_NOTES_TEMPLATE_FILENAME
        if (extras_path / constants.ZOOLS_NOTES_TEMPLATE_BAT_FILENAME).is_file():
            shutil.copy2(source_bat_file, extras_path)
            shutil.copy2(source_ps1_file, notes_template_destination_path)
            shutil.copy2(source_template_file, notes_template_destination_path)
            print(f"Re-copied Note Template .bat, .ps1, and template files on drive letter {drive_letter}.")
        else:
            shutil.copy2(source_bat_file, extras_path)
            shutil.copy2(source_ps1_file, notes_template_destination_path)
            shutil.copy2(source_template_file, notes_template_destination_path)
            print(f"Successfully added Note Template .bat, .ps1, and template files on drive letter {drive_letter}.")
        return 3
    return 0

def RemoveNoteTemplateScript(drive_letter : str):
    extras_path = Path(drive_letter + ":" + constants.EXTRAS_PATH)
    notes_template_destination_path = Path(drive_letter + ":" + constants.ZOOLS_NOTE_TEMPLATE_PATH)
    notes_template_destination_path.mkdir(parents=True, exist_ok=True)

    total_removing = 0
    # if the file exists, remove it.
    bat_file = extras_path / constants.ZOOLS_NOTES_TEMPLATE_BAT_FILENAME
    if bat_file.exists():
        bat_file.unlink()
        total_removing += 1
    else:
        print(f"There was a problem finding the notes template bat file at {bat_file}")

    ps1_file = Path(drive_letter + ":" + constants.ZOOLS_NOTE_TEMPLATE_PATH) / constants.ZOOLS_NOTES_TEMPLATE_PS1_FILENAME
    if ps1_file.exists():
        ps1_file.unlink()
        total_removing += 1
    else:
        print(f"There was a problem finding the notes template bat file at {ps1_file}")

    txt_file = Path(drive_letter + ":" + constants.ZOOLS_NOTE_TEMPLATE_PATH) / constants.ZOOLS_NOTES_TEMPLATE_FILENAME
    if txt_file.exists():
        txt_file.unlink()
        total_removing += 1
    else:
        print(f"There was a problem finding the notes template bat file at {txt_file}")

    return total_removing


def AddNoteTemplateGUIScript(drive_letter : str):
    if not constants.ADD_NOTE_TEMPLATE_GUI_SCRIPT:
        print("Adding note template GUI script is disabled")
        return 0

    extras_path = Path(drive_letter + ":" + constants.EXTRAS_PATH)
    ps1_destination_path = Path(drive_letter + ":" + constants.ZOOLS_NOTE_TEMPLATE_PATH)
    ps1_destination_path.mkdir(parents=True, exist_ok=True)
    if extras_path.is_dir():
        # move over bat script
        source_bat_file = os.getcwd() + "\\" + constants.SOURCE_TOOL_PATH + "\\" + constants.ZOOLS_NOTES_TEMPLATE_BAT_GUI_FILENAME
        source_ps1_file = os.getcwd() + "\\" + constants.SOURCE_TOOL_PATH + "\\" + constants.ZOOLS_NOTES_TEMPLATE_PS1_GUI_FILENAME
        source_ico_file = os.getcwd() + "\\" + constants.SOURCE_TOOL_PATH + "\\" + constants.ZOOLS_NOTES_TEMPLATE_ICO_GUI_FILENAME
        if (extras_path / constants.ZOOLS_NOTES_TEMPLATE_BAT_GUI_FILENAME).is_file():
            shutil.copy2(source_bat_file, extras_path)
            shutil.copy2(source_ps1_file, ps1_destination_path)
            shutil.copy2(source_ico_file, ps1_destination_path)
            print(f"Re-copied Note Template GUI .bat, .ps1, and .ico files on drive letter {drive_letter}.")
        else:
            shutil.copy2(source_bat_file, extras_path)
            shutil.copy2(source_ps1_file, ps1_destination_path)
            shutil.copy2(source_ico_file, ps1_destination_path)
            print(f"Successfully added Note Template GUI .bat, .ps1, and .ico on drive letter {drive_letter}.")
        return 3

def RemoveNoteTemplateGUIScript(drive_letter : str):
    extras_path = Path(drive_letter + ":" + constants.EXTRAS_PATH)
    ps1_destination_path = Path(drive_letter + ":" + constants.ZOOLS_NOTE_TEMPLATE_PATH)
    ps1_destination_path.mkdir(parents=True, exist_ok=True)

    total_removing = 0
    # if the file exists, remove it.
    bat_file = extras_path / constants.ZOOLS_NOTES_TEMPLATE_BAT_GUI_FILENAME
    if bat_file.exists():
        bat_file.unlink()
        total_removing += 1
    else:
        print(f"There was a problem finding the notes template gui bat file at {bat_file}")

    ps1_file = Path(drive_letter + ":" + constants.ZOOLS_NOTE_TEMPLATE_PATH) / constants.ZOOLS_NOTES_TEMPLATE_PS1_GUI_FILENAME
    if ps1_file.exists():
        ps1_file.unlink()
        total_removing += 1
    else:
        print(f"There was a problem finding the notes template gui ps1 file at {ps1_file}")

    ico_file = Path(drive_letter + ":" + constants.ZOOLS_NOTE_TEMPLATE_PATH) / constants.ZOOLS_NOTES_TEMPLATE_ICO_GUI_FILENAME
    if ico_file.exists():
        ico_file.unlink()
        total_removing += 1
    else:
        print(f"There was a problem finding the notes template gui ico file at {ico_file}")

    return total_removing

def AddDriveSizeUpdater(drive_letter:str):
    if not constants.ADD_UPDATE_DRIVE_SCRIPT:
        print("Adding drive update script is disabled")
        return 0

    # get URL reference from localkeys
    google_url = ""
    local_key_path = Path.cwd().parent / constants.LOCAL_KEYS_FILENAME
    if local_key_path.exists():
        with open(local_key_path, 'r') as local_keys_raw:
            local_keys_data = json.load(local_keys_raw)
            google_url = local_keys_data[constants.LOCAL_KEYS_UPDATE_DRIVE_URL_KEY]
    else:
        print("Local Key file is not found, thus ZOOLS_Update-Drive-Sizes.bat will not work. Aborting AddDriveSizeUpdater()...")
        return 0

    # get reference to extras path
    extras_path = Path(drive_letter + ":" + constants.EXTRAS_PATH)
    # prepare txt file destination
    update_drive_txt_dest_path = Path(drive_letter + ":" + constants.ZOOLS_UPDATE_DRIVE_TXT_DESTINATION_PATH)
    update_drive_txt_dest_path.mkdir(parents=True, exist_ok=True)
    # if the extras path exists, copy over
    if extras_path.is_dir():
        # move over bat/txt script
        source_bat_file = os.getcwd() + "\\" + constants.SOURCE_TOOL_PATH + "\\" + constants.ZOOLS_UPDATE_DRIVE_SIZE_SCRIPT_FILENAME
        source_txt_file = os.getcwd() + "\\" + constants.SOURCE_TOOL_PATH + "\\" + constants.ZOOLS_UPDATE_DRIVE_SIZE_DRIVENAMES_FILENAME
        if (extras_path / constants.ZOOLS_UPDATE_DRIVE_SIZE_SCRIPT_FILENAME).is_file():
            shutil.copy2(source_bat_file, extras_path)
            # after copying bat file, replace the url
            with open(extras_path / constants.ZOOLS_UPDATE_DRIVE_SIZE_SCRIPT_FILENAME, 'r', encoding="utf-8") as bat_file_raw:
                bat_file_contents = bat_file_raw.read()
            modified_bat_file = bat_file_contents.replace("REPLACE-HERE-WITH-URL", google_url)
            with open(extras_path / constants.ZOOLS_UPDATE_DRIVE_SIZE_SCRIPT_FILENAME, 'w', encoding="utf-8") as bat_file_raw:
                bat_file_raw.write(modified_bat_file)

            shutil.copy2(source_txt_file, update_drive_txt_dest_path)
            print(f"Re-copied Update Drive Size .bat and .txt files on drive letter {drive_letter}.")
        else:
            shutil.copy2(source_bat_file, extras_path)
            # after copying bat file, replace the url
            with open(extras_path / constants.ZOOLS_UPDATE_DRIVE_SIZE_SCRIPT_FILENAME, 'r', encoding="utf-8") as bat_file_raw:
                bat_file_contents = bat_file_raw.read()
            modified_bat_file = bat_file_contents.replace("REPLACE-HERE-WITH-URL", google_url)
            with open(extras_path / constants.ZOOLS_UPDATE_DRIVE_SIZE_SCRIPT_FILENAME, 'w', encoding="utf-8") as bat_file_raw:
                bat_file_raw.write(modified_bat_file)
            shutil.copy2(source_txt_file, update_drive_txt_dest_path)
            print(f"Successfully added Update Drive Size .bat and .txt files on drive letter {drive_letter}.")
        return 2
    return 0

def RemoveDriveSizeUpdater(drive_letter : str):
    extras_path = Path(drive_letter + ":" + constants.EXTRAS_PATH)
    update_drive_txt_path = Path(drive_letter + ":" + constants.ZOOLS_UPDATE_DRIVE_TXT_DESTINATION_PATH)
    update_drive_txt_path.mkdir(parents=True, exist_ok=True)

    total_removing = 0
    # if file exists, remove it
    bat_file = extras_path / constants.ZOOLS_UPDATE_DRIVE_SIZE_SCRIPT_FILENAME
    if bat_file.exists():
        bat_file.unlink()
        total_removing += 1
    else:
        print(f"There was a problem finding Update Drive bat file at {bat_file}")

    txt_file = Path(drive_letter + ":" + constants.ZOOLS_UPDATE_DRIVE_TXT_DESTINATION_PATH) / constants.ZOOLS_UPDATE_DRIVE_SIZE_DRIVENAMES_FILENAME
    if txt_file.exists():
        txt_file.unlink()
        total_removing += 1
    else:
        print(f"There was a problem finding Update Drive txt file at {txt_file}")

    return total_removing

def AddDisableVBSScript(drive_letter : str):
    if not constants.ADD_VBS_SCRIPTS:
        print("Adding VBS disabling scripts are disabled")
        return 0

    extras_path = Path(drive_letter + ":" + constants.EXTRAS_PATH)
    ps1_destination_path = Path(drive_letter + ":" + constants.ZOOLS_VBS_PS1_DESTINATION_PATH)
    ps1_destination_path.mkdir(parents=True, exist_ok=True)
    if extras_path.is_dir():
        # move over bat script
        source_bat_file = os.getcwd() + "\\" + constants.SOURCE_TOOL_PATH + "\\" + constants.ZOOLS_VBS_DISABLE_BAT_FILENAME
        source_ps1_file = os.getcwd() + "\\" + constants.SOURCE_TOOL_PATH + "\\" + constants.ZOOLS_VBS_DISABLE_PS1_FILENAME
        source_lock_bat_file = os.getcwd() + "\\" + constants.SOURCE_TOOL_PATH + "\\" + constants.ZOOLS_VBS_LOCK_BAT_FILENAME

        if (extras_path / constants.ZOOLS_VBS_DISABLE_BAT_FILENAME).is_file():
            shutil.copy2(source_bat_file, extras_path)
            shutil.copy2(source_ps1_file, ps1_destination_path)
            shutil.copy2(source_lock_bat_file, extras_path)
            print(f"Re-copied VBS Disable/Lock .bat and .ps1 files on drive letter {drive_letter}.")
        else:
            shutil.copy2(source_bat_file, extras_path)
            shutil.copy2(source_ps1_file, ps1_destination_path)
            shutil.copy2(source_lock_bat_file, extras_path)
            print(f"Successfully added VBS Disable/Lock .bat and .ps1 files on drive letter {drive_letter}.")
        return 3

def RemoveDisableVBSScript(drive_letter : str):
    extras_path = Path(drive_letter + ":" + constants.EXTRAS_PATH)
    ps1_destination_path = Path(drive_letter + ":" + constants.ZOOLS_VBS_PS1_DESTINATION_PATH)
    ps1_destination_path.mkdir(parents=True, exist_ok=True)

    total_removing = 0
    # if the file exists, remove it.
    bat_file = extras_path / constants.ZOOLS_VBS_DISABLE_BAT_FILENAME
    if bat_file.exists():
        bat_file.unlink()
        total_removing += 1
    else:
        print(f"There was a problem finding the VBS Disable .bat file at {bat_file}")

    lock_bat_file = extras_path / constants.ZOOLS_VBS_LOCK_BAT_FILENAME
    if lock_bat_file.exists():
        lock_bat_file.unlink()
        total_removing += 1
    else:
        print(f"There was a problem finding the VBS Lock .bat file at {lock_bat_file}")

    ps1_file = Path(drive_letter + ":" + constants.ZOOLS_VBS_PS1_DESTINATION_PATH) / constants.ZOOLS_VBS_DISABLE_PS1_FILENAME
    if ps1_file.exists():
        ps1_file.unlink()
        total_removing += 1
    else:
        print(f"There was a problem finding the VBS .ps1 file at {ps1_file}")

    return total_removing



def RemoveUpdates(drive):
    operation_start = time.perf_counter()
    total_modifications = 0

    print(f"=== Attempting to Uninstall {drive[1]} on drive letter {drive[0]}: ...")

    total_modifications += RevertRats(drive[0])
    total_modifications += RemoveSerialScript(drive[0])
    total_modifications += RemoveNoteTemplateScript(drive[0])
    total_modifications += RemoveNoteTemplateGUIScript(drive[0])
    total_modifications += RemoveDriveSizeUpdater(drive[0])
    total_modifications += RemoveDisableVBSScript(drive[0])

    print(f"Operations took {time.perf_counter() - operation_start:.3f} seconds")
    print(f"= Removed {total_modifications} total updates to {drive[1]} on {drive[0]}.")


def PerformUpdate(drive):
    operation_start = time.perf_counter()
    total_modifications = 0

    print(f"=== Attempting to Modify {drive[1]} on drive letter {drive[0]}: ...")

    total_modifications += ModifyRats(drive[0])
    total_modifications += AddSerialScript(drive[0])
    total_modifications += AddNoteTemplateScript(drive[0])
    total_modifications += AddNoteTemplateGUIScript(drive[0])
    total_modifications += AddDriveSizeUpdater(drive[0])
    total_modifications += AddDisableVBSScript(drive[0])

    print(f"Operations took {time.perf_counter() - operation_start:.3f} seconds")
    print(f"= Made {total_modifications} total modifications to {drive[1]}!!!")


def PerformUpdateGUI():
    global global_drive_info, currently_updating
    if currently_updating:
            return -1
    currently_updating = True
    for each_drive in global_drive_info:
        if each_drive[0] in drive_enablement.keys():
            if drive_enablement[each_drive[0]].get():
                PerformUpdate(each_drive)
                SetLastModifiedDateOnDrive(each_drive[0], str(datetime.now(timezone(timedelta(hours=-7)))))
    currently_updating = False
    RefreshDriveList(drive_list_frame, detect_drives=True, run_function_again=False)

def RemoveUpdateGUI():
    global global_drive_info, currently_updating
    if currently_updating:
        return -1
    currently_updating = True
    for each_drive in global_drive_info:
        if each_drive[0] in drive_enablement.keys():
            if drive_enablement[each_drive[0]].get():
                RemoveUpdates(each_drive)
                DeleteZoolsDataFileOnDrive(each_drive[0])
    currently_updating = False
    RefreshDriveList(drive_list_frame, detect_drives=True, run_function_again=False)



# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#     GUI Tkinter Functions
# # # # # # # # # # # # # # # # # # # #            

def ProduceWindow():
    root.title("Zools GUI")
    root.geometry("1200x700")

    top_frame.pack(fill=tk.X)

    top_label.pack(side=tk.TOP, pady=(15, 0))

    version_label.config(text=f"Version: {GetVersionNameFromNumber(constants.CURRENT_VERSION)} (v{constants.CURRENT_VERSION})")
    version_label.pack(side=tk.BOTTOM, anchor=tk.SE, padx=5, pady=3)

    AddConfigurationOptions()

    EnsureLeftPaneFits()

    root.mainloop()

def AddConfigurationOptions():
    # Header stuff
    paned_window.pack(fill=tk.BOTH, expand=True)
    paned_window.add(left_pane)


    left_label.pack(pady=20, padx=10)

    # Drive Frame
    drive_list_frame.pack(fill=tk.BOTH, expand=True)

    global drive_enablement
    RefreshDriveList(drive_list_frame)

    # Bottom Frame (buttons)
    bottom_frame.pack(side=tk.BOTTOM, fill=tk.X)
    bottom_frame.pack_propagate(False)

    refresh_button = tk.Button(bottom_frame, text="Refresh", command=lambda: RefreshDriveList(drive_list_frame, detect_drives=True, run_function_again=False), font=("Sitka Heading Semibold", 20))
    refresh_button.grid(row=0, column=0, sticky="ew", padx=5, pady=10)

    remove_button = tk.Button(bottom_frame, text="Uninstall", command=RemoveUpdateGUI, font=("Sitka Heading Semibold", 20), bg="#FD6E6E")
    remove_button.grid(row=0, column=1, sticky="ew", padx=5, pady=10)

    update_button = tk.Button(bottom_frame, text="ZODIFY", command=PerformUpdateGUI, font=("Sitka Heading Semibold", 20), bg="#71EB61")
    update_button.grid(row=0, column=2, sticky="ew", padx=5, pady=10)

    bottom_frame.columnconfigure((0, 1, 2), weight=1)

    # Main Text Section
    paned_window.add(right_pane)

    right_label = tk.Label(right_pane, text="Welcome to Zools!", font=("Sitka Heading Semibold", 20))
    right_label.pack(pady=20, padx=10)

    blog_nav_frame.pack(side=tk.BOTTOM, pady=(0, 10))

    previous_blog_button.config(command=lambda: SetBlog(GetPreviousBlog()))
    previous_blog_button.pack(side=tk.LEFT, padx=5)

    current_blog_button.config(command=lambda: SetBlog(GetCurrentBlogContent()))
    current_blog_button.pack(side=tk.LEFT, padx=5)

    next_blog_button.config(command=lambda: SetBlog(GetNextBlog()))
    next_blog_button.pack(side=tk.LEFT, padx=5)


    text_frame.pack(fill="both", expand=True, padx=10, pady=(10, 10))

    scrollbar.pack(side="right", fill="y")
    text_box.pack(side="left", fill="both", expand=True)
    scrollbar.config(command=text_box.yview)

    large_text = GetClosestBlog(constants.CURRENT_VERSION)
    text_box.insert("1.0", large_text)
    text_box.config(state="disabled")



def RefreshDriveList(drive_list_frame, detect_drives=False, run_function_again=True):
    global global_drive_info, drive_enablement, currently_updating

    if currently_updating:
        if run_function_again:
            root.after(2_000, lambda: RefreshDriveList(drive_list_frame, detect_drives=True))
        return

    if detect_drives:
        if constants.DBG_USE_DUMMY_DRIVES:
            global_drive_info = GenerateDummyDriveList()
        else:
            global_drive_info = GetToolDrives(GetConnectedDrives())

    current_drives = {drive[0] for drive in global_drive_info}

    for letter in list(drive_enablement.keys()):
        if letter not in current_drives:
            del drive_enablement[letter]

    for widget in drive_list_frame.winfo_children():
        widget.destroy()

    global drive_label_list
    drive_label_list.clear()
    for i, each_drive in enumerate(global_drive_info):
        letter = each_drive[0]
        row = i * 3

        if letter not in drive_enablement:
            drive_enablement[letter] = tk.BooleanVar(master=root, value=True)

        lbl = tk.Label(drive_list_frame, text=f"{each_drive[1]} ({letter}:)", font=("Cascadia Code", 12, "bold"), bg=GetColorFromVersionKey(current_blog_version, "LeftPanelBG"))
        lbl.grid(row=row, column=0, pady=(5, 0), padx=10, columnspan=2)
        drive_label_list.append(lbl)

        if constants.DBG_DISPLAY_TIMESTAMP_AS_NOW:
            last_date_updated = datetime.now(timezone(timedelta(hours=-7)))
            last_date_zodded = datetime.now(timezone(timedelta(hours=-7)))
        else:
            last_date_updated = GetLastDateUpdatedFromDrive(letter)
            last_date_zodded = GetLastDateZoddedFromDrive(letter)

        last_date_updated_timestamp = last_date_updated
        last_date_zodded_timestamp = last_date_zodded

        if last_date_zodded is None:
            last_date_zodded = "Not Zodified"
        else:
            last_date_zodded = datetime.fromisoformat(last_date_zodded)
            last_date_zodded_timestamp = last_date_zodded
            first_part = last_date_zodded.strftime("%a, %b %#d")
            last_part = last_date_zodded.strftime(" %Y (%#I:%M %p)").lower()
            day = int(last_date_zodded.strftime("%#d"))
            last_date_zodded = f"{first_part}{GetOrdinalSuffix(day)}{last_part}"

        if last_date_updated is None:
            last_date_updated = "Not Updated"
        else:
            last_date_updated = datetime.strptime(last_date_updated, "%Y-%m-%d")
            last_date_updated_timestamp = last_date_updated
            date_part = last_date_updated.strftime("%a, %b %#d")
            day = int(last_date_updated.strftime("%#d"))
            last_date_updated = (f"{date_part}{GetOrdinalSuffix(day)}{last_date_updated.strftime(' %Y')}")

            try:
                days_since_update = (datetime.now() - last_date_updated_timestamp).days
            except AttributeError:
                days_since_update = -1
            try:
                days_since_zodded = (datetime.now() - last_date_zodded_timestamp.replace(tzinfo=None)).days
            except AttributeError:
                days_since_zodded = -1


            zodded_version_number = f"{GetVersionNumberFromZoddedDrive(letter)}"
            zodded_version_name = GetVersionNameFromNumber(zodded_version_number)
            if zodded_version_name != "":
                zodded_version_name = "(" + zodded_version_name + ")"
                
            days_updated_color = GetDaysSinceUpdateColor(days_since_update)
            days_zodded_color = GetDaysSinceZoddedColor(days_since_zodded)
            version_color = GetVersionNumberColor(zodded_version_number)

            if zodded_version_number == "None":
                zodded_version_number = "Unknown"
            else:
                zodded_version_number = "v" + zodded_version_number

            updated_subtitle = tk.Label(drive_list_frame, text=f" Last Updated: {last_date_updated}", font=("Cascadia Code", 10), fg=days_updated_color, bg=GetColorFromVersionKey(current_blog_version, "LeftPanelBG"))
            updated_subtitle.grid(row=row + 1, column=0, padx=10, sticky="w")
            drive_label_list.append(updated_subtitle)

            # zodded_subtitle = tk.Label(drive_list_frame, text=f" Last Zodded: {last_date_zodded}", font=("Cascadia Code", 10), fg=days_zodded_color, bg=GetColorFromVersionKey(current_blog_version, "LeftPanelBG"))
            # zodded_subtitle.grid(row=row + 2, column=0, padx=10, sticky="w")
            # drive_label_list.append(zodded_subtitle)

            zodded_version = tk.Label(drive_list_frame, text=f"Zools Version: {zodded_version_number} {zodded_version_name}", font=("Cascadia Code", 10), fg=version_color, bg=GetColorFromVersionKey(current_blog_version, "LeftPanelBG"))
            zodded_version.grid(row=row + 2, column = 0, pady=(0, 10), padx=10, sticky="w")
            drive_label_list.append(zodded_version)

            # checkbox = tk.Checkbutton(drive_list_frame, variable=drive_enablement[letter], anchor="center", command=lambda d=letter: CheckButtonModified(d))
            checkbox = CustomCheckbutton(drive_list_frame, variable=drive_enablement[letter], command=lambda d=letter: CheckButtonModified(d), size=24)
            checkbox.grid(row=row, column=1, rowspan=3)
            
    drive_list_frame.columnconfigure((0, 1), weight=1)
    EnsureLeftPaneFits()
    if run_function_again:
        root.after(constants.REFRESH_DRIVE_LIST_TIMEOUT_MILLISECONDS, lambda: RefreshDriveList(drive_list_frame, detect_drives=True))
        
def EnsureLeftPaneFits():
    root.update_idletasks()

    # A sash only exists when the PanedWindow has multiple panes
    if len(paned_window.panes()) < 2:
        return

    required_width = left_pane.winfo_reqwidth() + 10

    try:
        current_width = paned_window.sash_coord(0)[0]
    except tk.TclError:
        return

    if required_width > current_width:
        paned_window.sash_place(0, required_width, 0)

def EnforceLeftPaneMinimum(event=None):
    root.update_idletasks()

    if len(paned_window.panes()) < 2:
        return

    min_width = left_pane.winfo_reqwidth() + 10
    current_width = paned_window.sash_coord(0)[0]

    if current_width < min_width:
        paned_window.sash_place(0, min_width, 0)

def CheckButtonModified(id):
    global drive_enablement
    print(f"Drive {id} is now {drive_enablement[id].get()}")


# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#     Blog Reading Utilities  
# # # # # # # # # # # # # # # # # # # # 

def GetCurrentBlogContent():
    # what i want here, is that if the last blog content was, let's say, 0.1.0, and it's currently version 0.1.1, i want it to display 0.1.0's content if there is no content for 0.1.1. 
    # however, if there's more recent content, like 0.2.0, i don't want it to display that if the current version is 0.1.1. 
    # basically, display the version's blog content. If there's none, display the last blog content available. 
    text = GetBlogContent(constants.CURRENT_VERSION)
    if text.find('[') == -1:
        return text
    else:
        global current_blog_version
        current_blog_version = constants.CURRENT_VERSION
        return text

def GetBlogContent(version):
    data = GetAllBlogData()
    if version in data:
        return data[version]
    return f"No blog post found for Version {version}."

def GetClosestBlog(version):
    data = GetAllBlogData()
    versions = list(data.keys())
    sorted_versions = sorted(versions, key=ComparableSemVer)
    for i in range(len(sorted_versions)-1, -1, -1):
        if ComparableSemVer(version) >= ComparableSemVer(sorted_versions[i]):
            return data[sorted_versions[i]]
    return f"Version '{version}' either doesn't have a previous version or there is a parsing error."

def GetClosestVersion(version):
    data = GetAllBlogData()
    versions = list(data.keys())
    sorted_versions = sorted(versions, key=ComparableSemVer)
    for i in range(len(sorted_versions)-1, -1, -1):
        if ComparableSemVer(version) >= ComparableSemVer(sorted_versions[i]):
            return sorted_versions[i]
    return f"Version '{version}' either doesn't have a previous version or there is a parsing error."

def GetNextBlog():
    global current_blog_version
    version = current_blog_version

    data = GetAllBlogData()
    versions = list(data.keys())
    sorted_versions = sorted(versions, key=ComparableSemVer)

    if not version in versions:
        version = GetClosestVersion(version)
    if (sorted_versions.index(version) + 1) >= len(sorted_versions):
        # cant go any higher
        return data[version]
    else:
        current_blog_version = sorted_versions[sorted_versions.index(version) + 1]
        return data[current_blog_version]

def GetPreviousBlog():
    global current_blog_version
    version = current_blog_version
    data = GetAllBlogData()
    versions = list(data.keys())
    sorted_versions = sorted(versions, key=ComparableSemVer)
    if not version in versions:
        version = GetClosestVersion(version)
    
    if (sorted_versions.index(version) - 1) < 0:
        # cant go any lower
        return data[version]
    else:
        current_blog_version = sorted_versions[sorted_versions.index(version) - 1]
        return data[current_blog_version]


def SetBlog(text_to_set):
    text_box.config(state="normal")
    text_box.delete("1.0", tk.END)
    text_box.insert("1.0", text_to_set)
    text_box.config(state="disabled") 

    SetAllBackgroundColorFromVersion(current_blog_version)

def GetAllBlogData():
    blog_file_path = os.getcwd() + "\\" + constants.BLOG_FILE_NAME
    with open(blog_file_path, 'r') as blog_raw:
        data = json.load(blog_raw)
    return data
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#     Date Reading/Writing Utilities  
# # # # # # # # # # # # # # # # # # # # 

def GetLastDateZoddedFromDrive(letter):
    zools_data_path = Path(letter + ":\\" + constants.ZOOLS_DATA_FILE_PATH + "\\" + constants.ZOOLS_DATA_FILE)
    data = {}
    if zools_data_path.is_file():
        with open(zools_data_path, 'r', encoding='utf-8') as file_raw:
            data = json.load(file_raw)
        if constants.ZKEY_LAST_DATE_UPDATED in data:
            return data[constants.ZKEY_LAST_DATE_UPDATED]
    return None

def GetVersionNumberFromZoddedDrive(letter):
    zools_data_path = Path(letter + ":\\" + constants.ZOOLS_DATA_FILE_PATH + "\\" + constants.ZOOLS_DATA_FILE)
    data = {}
    if zools_data_path.is_file():
        with open(zools_data_path, 'r', encoding='utf-8') as file_raw:
            data = json.load(file_raw)
        if constants.ZKEY_LAST_DATE_UPDATED_VERSION in data:
            return data[constants.ZKEY_LAST_DATE_UPDATED_VERSION]
    return None

def GetLastDateUpdatedFromDrive(letter):
    timestamp_updated_path = Path(letter + ":\\" + constants.DDR_DATE_MODIFIED_PATH + "\\" + constants.DDRTOOLS_DATE_MODIFIED_TIMESTAMP_FILE)
    data = {}
    if timestamp_updated_path.is_file():
        with open(timestamp_updated_path, 'r', encoding='utf-8') as file_raw:
            data = file_raw.readline().strip()
        return data
    return None

def SetLastModifiedDateOnDrive(letter, time_to_set):
    Path(letter + ":\\" + constants.ZOOLS_DATA_FILE_PATH ).mkdir(parents=True, exist_ok=True)

    zools_data_path = Path(letter + ":\\" + constants.ZOOLS_DATA_FILE_PATH + "\\" + constants.ZOOLS_DATA_FILE)
    data = {}
    if zools_data_path.is_file():
        with open(zools_data_path, 'r', encoding='utf-8') as file_raw:
            data = json.load(file_raw)
    data[constants.ZKEY_LAST_DATE_UPDATED] = time_to_set
    data[constants.ZKEY_LAST_DATE_UPDATED_VERSION] = constants.CURRENT_VERSION
    WriteToZoolsDataFile(zools_data_path, data)
    
def WriteToZoolsDataFile(pathToWriteTo, dataToWrite):
    with open(pathToWriteTo, 'w', encoding='utf-8') as filePointer:
        json.dump(dataToWrite, filePointer, indent=4, sort_keys=True)

    # Make file hidden on Windows system (this totally breaks on anything else lol)
    #FILE_ATTRIBUTE_HIDDEN = 0x02
    #success = ctypes.windll.kernel32.SetFileAttributesW(str(pathToWriteTo), FILE_ATTRIBUTE_HIDDEN)

def DeleteZoolsDataFileOnDrive(letter):
    zools_data_directory = Path(letter + ":\\" + constants.ZOOLS_DATA_FILE_PATH)
    if zools_data_directory.is_dir():
        # remove files in zools data directory
        zools_data_file = zools_data_directory / constants.ZOOLS_DATA_FILE
        try: 
            zools_data_file.unlink()
        except:
            print(f"There was an error removing the zools data file at {zools_data_file}")

        zools_note_template_file = zools_data_directory / constants.ZOOLS_NOTES_TEMPLATE_FILENAME
        try:
            zools_note_template_file.unlink()
        except:
            print(f"File {zools_note_template_file} could not be found, most likely removed already.")
            
        zools_note_template_ps1_file = zools_data_directory / constants.ZOOLS_NOTES_TEMPLATE_PS1_FILENAME
        try:
            zools_note_template_ps1_file.unlink()
        except:
            print(f"File {zools_note_template_ps1_file} could not be found, most likely removed already.")
        zools_note_template_ps1_gui_file = zools_data_directory / constants.ZOOLS_NOTES_TEMPLATE_PS1_GUI_FILENAME
        try:
            zools_note_template_ps1_gui_file.unlink()
        except:
            print(f"File {zools_note_template_ps1_gui_file} could not be found, most likely removed already.")

        # Now that the directory is empty, attempt to remove the directory
        try:
            zools_data_directory.rmdir()
            print(f"Removed the Zools data directory at {zools_data_directory}")
        except:
            print(f"There was an ERROR removing the zools data directory at {zools_data_directory}.")
    else:
        print(f"There was an error locating the zools data directory at {zools_data_directory} as either the location has moved or it never existed.")

# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#        Misc/Debug Functions         
# # # # # # # # # # # # # # # # # # # # 

def GetConnectedDrives():
    drive_info = []
    bitmask = ctypes.windll.kernel32.GetLogicalDrives()

    DRIVE_REMOVABLE = 2
    DRIVE_FIXED = 3

    start = time.perf_counter()
    for i in range(26):
        if not bitmask & (1 << i):
            continue
    
        letter = chr(65 + i)
        root = f"{letter}:\\"

        drive_type = ctypes.windll.kernel32.GetDriveTypeW(root)

        if drive_type not in (DRIVE_REMOVABLE, DRIVE_FIXED):
            continue

        volume_name = ctypes.create_unicode_buffer(261)

        success = ctypes.windll.kernel32.GetVolumeInformationW(root, volume_name, len(volume_name), None, None, None, None, 0)


        if success:
            drive_info.append((letter, volume_name.value))

    elapsed = time.perf_counter() - start
    print(f"Refreshed drive list. Took {elapsed:.3f}s")

    return drive_info

def GetToolDrives(connected_drives):
    tool_drives = []
    for drive in connected_drives:
        if drive[1].upper() in [i.upper() for i in constants.DDRTOOLS_DRIVE_NAMES]:
            tool_drives.append(drive)
    return tool_drives

def SetGlobalDrives(drive):
    global global_drive_info
    global_drive_info = drive

def GetVersionNumberColor(version):
    if version == "None":
        return "#000000"
    elif ComparableSemVer(version) < ComparableSemVer(constants.CURRENT_VERSION):
        return constants.COLOR_DDRTOOLS_DAYS_SINCE_UPDATED_BAD
    return constants.COLOR_DDRTOOLS_DAYS_SINCE_UPDATED_GOOD


def GetOrdinalSuffix(day):
    if day >= 11 and day <= 13:
        return "th"
    
    last_digit = day % 10
    if last_digit == 1:
        return "st"
    elif last_digit == 2:
        return "nd"
    elif last_digit == 3:
        return "rd"
    else:
        return "th"

def GetVersionNameFromNumber(versionNumber : str):
    name = ""
    if versionNumber != "Unknown" and versionNumber != "None":
        verMajor, verMinor, verFix = versionNumber.split(".")
        name += constants.VERSION_NAMING_SCHEMES[verMajor]["NAME"] + " " + constants.VERSION_NAMING_SCHEMES[verMajor][verMinor] + " "
        # get roman numberal and append
        if verFix == "0":
            name += constants.HOTFIX_VERSION_ZERO_NAME
        else:
            name += int_to_roman(int(verFix))
    return name

def SetAllBackgroundColorFromVersion(versionNumber:str):


    left_pane.configure(bg=GetColorFromVersionKey(versionNumber, "LeftPanelBG"))
    left_label.config(bg=GetColorFromVersionKey(versionNumber, "LeftPanelBG"))

    drive_list_frame.configure(bg=GetColorFromVersionKey(versionNumber, "LeftPanelBG"))
    bottom_frame.configure(bg=GetColorFromVersionKey(versionNumber, "LeftPanelButtonBG"))

    top_frame.configure(bg=GetColorFromVersionKey(versionNumber, "HeaderBG"))

    previous_blog_button.configure(bg=GetColorFromVersionKey(versionNumber, "MainPanelButton"))
    current_blog_button.configure(bg=GetColorFromVersionKey(versionNumber, "MainPanelButton"))
    next_blog_button.configure(bg=GetColorFromVersionKey(versionNumber, "MainPanelButton"))
    for each_label in drive_label_list:
        each_label.config(bg=GetColorFromVersionKey(versionNumber, "LeftPanelBG"))

    top_label.config(bg=GetColorFromVersionKey(versionNumber, "HeaderBG"))
    version_label.config(bg=GetColorFromVersionKey(versionNumber, "HeaderBG"))


# i didnt write this
def int_to_roman(num: int) -> str:
    if not (0 < num < 4000):
        raise ValueError("Roman numerals only support integers between 1 and 3999.")

    # Mapping must include both single symbols and subtractive pairs
    roman_map = [
        (1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'),
        (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'),
        (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')
    ]
    
    result = []
    for value, symbol in roman_map:
        if num == 0:
            break
        count, num = divmod(num, value)
        result.append(symbol * count)
        
    return "".join(result)

def ComparableSemVer(sem_ver:str):
    return_list = []
    for each_num in sem_ver.split("."):
        return_list.append(int(each_num))
    return return_list 

def GenerateDummyDriveList():
    # tool drive cant be C so add it to the pool of unavailable drive letters
    unavailable_letters = ['C']
    dummy_drives = []

    # Generate a random of 1 - 7 drives
    for j in range(0, random.randint(1, 7)):
        # randomly choose a drive letter that hasnt be chosen already
        letter_chosen = 'C'
        while letter_chosen in unavailable_letters:
            letter_chosen = random.choice(string.ascii_uppercase)

        # 50% chance to be named multi instead of single
        dummy_tool_name_source = constants.DDRTOOLS_DRIVE_NAME_SINGLE
        if random.randint(0, 1) % 2 == 0:
            dummy_tool_name_source = constants.DDRTOOLS_DRIVE_NAME_MULTI
        dummy_tool_name_source.upper()

        # randomize the capitalization of the drive name
        dummy_tool_name = ""
        for i in range(0, len(dummy_tool_name_source)):
            # 50% chance for each letter to be lowercase
            if random.randint(0, 1) % 2 == 0:
                dummy_tool_name += dummy_tool_name_source[i].lower()
            else:
                dummy_tool_name += dummy_tool_name_source[i]

        dummy_drives.append((letter_chosen, dummy_tool_name))
        unavailable_letters.append(letter_chosen)

    return dummy_drives

def GetDaysSinceUpdateColor(days_since):
    if days_since < 0:
        return "#000000"
    elif days_since < constants.DDRTOOLS_DAYS_SINCE_UPDATED_OKAY:
        return constants.COLOR_DDRTOOLS_DAYS_SINCE_UPDATED_GOOD
    elif days_since < constants.DDRTOOLS_DAYS_SINCE_UPDATED_BAD:
        return constants.COLOR_DDRTOOLS_DAYS_SINCE_UPDATED_OKAY
    return constants.COLOR_DDRTOOLS_DAYS_SINCE_UPDATED_BAD

def GetDaysSinceZoddedColor(days_since):
    if days_since < 0:
            return "#000000"
    elif days_since < constants.ZOOLS_DAYS_SINCE_UPDATED_OKAY:
        return constants.COLOR_ZOOLS_DAYS_SINCE_UPDATED_GOOD
    elif days_since < constants.ZOOLS_DAYS_SINCE_UPDATED_BAD:
        return constants.COLOR_ZOOLS_DAYS_SINCE_UPDATED_OKAY
    return constants.COLOR_ZOOLS_DAYS_SINCE_UPDATED_BAD
        


# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#    MAIN PROGRAM 
# # # # # # # # # # # # # # # # # # # # 

def main():
    print("Welcome to Zools, please close this live-log when done.")
    drive_info = GetConnectedDrives()
    # filter by only tools
    tool_drives = GetToolDrives(drive_info)

    # set the global drives
    SetGlobalDrives(tool_drives)

    if constants.DO_GUI:
        if constants.DBG_USE_DUMMY_DRIVES:
            dummy_drive_list = GenerateDummyDriveList()
            print(dummy_drive_list)
            SetGlobalDrives(dummy_drive_list)
        ProduceWindow()
        return
    
    for drive in tool_drives:
        PerformUpdate(drive)

    if len(tool_drives) < 1:
        print("There were no tool drives detected. Please insert new drives and run this program again.")


main()