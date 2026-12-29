# File Paths
SOURCE_TOOL_PATH = r"\CopyingSources"

RAT_PATHS = [
    r"\DDRTools\PC\service\app\misc\rat_list.txt",
    r"\DDRTools\PC\eval\win-x64\rats.txt",
    r"\DDRTools\PC\eval\win-arm64\rats.txt"
]
NEW_RAT_LIST = [
    "*HopToDesk*\n"
]
EXTRAS_PATH = r"\_extras"
DDR_DATE_MODIFIED_PATH = r""
ZOOLS_DATA_FILE_PATH = r"\_extras\src\Zools"
ZOOLS_NOTE_TEMPLATE_PATH = r"\_extras\src\Zools"
ZOOLS_UPDATE_DRIVE_TXT_DESTINATION_PATH = r"\_extras\src\Zools"
ZOOLS_VBS_PS1_DESTINATION_PATH = r"\_extras\src\Zools"

# NAMING CONSTANTS 
GRAB_SERIALS_SCRIPT_NAME = "ZOOLS_Grab-Serial.bat"
DDRTOOLS_DRIVE_NAMES = [r"DDRX_PE", r"DDRx_Multi", r"DDRx_11_25H2"]
ZOOLS_DATA_FILE = "ZoolsDataFile.txt"
DDRTOOLS_DATE_MODIFIED_TIMESTAMP_FILE = ".timestamp"
BLOG_FILE_NAME = "blogs.json"
ZOOLS_NOTES_TEMPLATE_FILENAME = "Note_Template.txt"
ZOOLS_NOTES_TEMPLATE_BAT_FILENAME = "ZOOLS_Notes-Template-Insert.bat"
ZOOLS_NOTES_TEMPLATE_PS1_FILENAME = "ZOOLS_Notes-Template-Insert.ps1"
ZOOLS_NOTES_TEMPLATE_BAT_GUI_FILENAME = "ZOOLS_Notes-Template-GUI.bat"
ZOOLS_NOTES_TEMPLATE_PS1_GUI_FILENAME = "ZOOLS_Notes-Template-GUI.ps1"
ZOOLS_UPDATE_DRIVE_SIZE_SCRIPT_FILENAME = "ZOOLS_Update-Drive-Sizes.bat"
ZOOLS_UPDATE_DRIVE_SIZE_DRIVENAMES_FILENAME = "Drive_Names.txt"
ZOOLS_VBS_DISABLE_BAT_FILENAME = "ZOOLS_VBS_1_Disable.bat"
ZOOLS_VBS_DISABLE_PS1_FILENAME = "ZOOLS_VBS_1_Disable.ps1"
ZOOLS_VBS_LOCK_BAT_FILENAME = "ZOOLS_VBS_2_Lock.bat"
ZOOLS_NOTES_TEMPLATE_ICO_GUI_FILENAME = "zools-notesgui.ico"

HOTFIX_VERSION_ZERO_NAME = "Release"
LOCAL_KEYS_FILENAME = "LocalKeys.txt"
LOCAL_KEYS_UPDATE_DRIVE_URL_KEY = "UpdateDriveSizeURL"


# BOOLS
MODIFY_RAT_LIST = False
ADD_SERIAL_SCRIPT = True
DO_GUI = True
MODIFY_RAT_PATH = [
    True,
    True,
    True
]
ADD_NOTE_TEMPLATE_SCRIPT = False
ADD_NOTE_TEMPLATE_GUI_SCRIPT = True
ADD_UPDATE_DRIVE_SCRIPT = True
ADD_VBS_SCRIPTS = False

# NUMBERS
#DDRTOOLS_DAYS_SINCE_UPDATED_GOOD = 0  # 0 - 1,    Good
DDRTOOLS_DAYS_SINCE_UPDATED_OKAY = 2  # 2 - 4,   ok
DDRTOOLS_DAYS_SINCE_UPDATED_BAD = 5   # 5 - inf, bad

#ZOOLS_DAYS_SINCE_UPDATED_GOOD = 0  # 0 - 1,    Good
ZOOLS_DAYS_SINCE_UPDATED_OKAY = 2  # 2 - 4,   ok
ZOOLS_DAYS_SINCE_UPDATED_BAD = 5   # 5 - inf, bad

REFRESH_DRIVE_LIST_TIMEOUT_MILLISECONDS = 8000


# KEYS
ZKEY_LAST_DATE_UPDATED = "last_date_updated"
ZKEY_LAST_DATE_UPDATED_VERSION = "last_date_updated_version"
CURRENT_VERSION = "2.1.0"



# # # GUI THINGS # # # 
# COLORS
COLOR_DDRTOOLS_DAYS_SINCE_UPDATED_GOOD = "#17a704"
COLOR_DDRTOOLS_DAYS_SINCE_UPDATED_OKAY = "#918700"
COLOR_DDRTOOLS_DAYS_SINCE_UPDATED_BAD = "#da0000"
COLOR_ZOOLS_DAYS_SINCE_UPDATED_GOOD = "#17a704"
COLOR_ZOOLS_DAYS_SINCE_UPDATED_OKAY = "#918700"
COLOR_ZOOLS_DAYS_SINCE_UPDATED_BAD = "#da0000"

GUI_THEME_COLORS = {
    "Red": {
        "HeaderBG": "#d99b9b",
        "LeftPanelBG" : "#ffc5c5",
        "LeftPanelButtonBG" : "#d99b9b",
        "MainPanelButton": "#FFB0B0"
    },
    "Blue": {
        "HeaderBG": "#a69bd9",
        "LeftPanelBG" : "#d9c5ff",
        "LeftPanelButtonBG" : "#9f9bd9",
        "MainPanelButton": "#B1B0FF"
    },
    "Green": {
        "HeaderBG": "#9bd99e",
        "LeftPanelBG" : "#c5ffcd",
        "LeftPanelButtonBG" : "#9bd99e",
        "MainPanelButton": "#B0FFB4"
    },
}

# VERSION NAMES
# major: Color
# minor: celestial body
# roman numeral
VERSION_NAMING_SCHEMES = {
    "0": {
        "NAME": "Red",
            "0" : "Mercury",
            "1" : "Venus",
            "2" : "Earth",
            "3" : "Mars",
            "4" : "Jupiter",
            "5" : "Saturn",
            "6" : "Uranus",
            "7" : "Neptune",
    },
    "1": {
        "NAME": "Blue",  # b words that coincide to fresh, nature, earthy feeling 
            "0" : "Basin",
            "1" : "Branch",
            "2" : "Bark",
            "3" : "Bush",
            "4" : "Beach",
            "5" : "Boonie",
            "6" : "Bench",
            "7" : "Breeze",
            "8" : "Birdhouse",
            "9" : "Ball",
    },
    "2": {
        "NAME": "Green",  # words that are about weather
            "0" : "Thunder",
            "1" : "Monsoon",
            "2" : "Flood",
            "3" : "Hail",
            "4" : "Shower",
            "5" : "Snow",
            "6" : "Sleet",
            "7" : "Slush",
            "8" : "Sprinkle",
            "9" : "Downpour",
    }
}

# DEBUG CONSTANTS
DBG_USE_DUMMY_DRIVES = False
DBG_DISPLAY_TIMESTAMP_AS_NOW = False