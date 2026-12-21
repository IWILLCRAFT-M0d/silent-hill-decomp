import argparse
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List
import concurrent.futures as con_fut

import splat.scripts.split as split
import splat.util.conf as split_info
from ninja import ninja_syntax

# For multi-version support
RELEASES = {
    "USA"  : {
        "SER" : "SLUS-00707", # Serial
        "EXE" : "SLUS_007.07" # Executable
    },
    "EUR"  : {
        "SER" : "SLES-01514", # Serial
        "EXE" : "SLES_015.14" # Executable
    },
    "JAP0" : {
        "SER" : "SLPM-86192", # Serial
        "EXE" : "SLPM_861.92" # Executable
    },
    "JAP1" : {
        "SER" : "SLPM-86498", # Serial
        "EXE" : "SLPM_861.92" # Executable
    },
    "JAP2" : {
        "SER" : "SLPM-87029", # Serial
        "EXE" : "SLPM_861.92" # Executable
    }
}

@dataclass
class YAML_INFO:
    SPLIT_ENTRIES: List[str]
    SPLIT_BASENAME: str
    SPLIT_SRC: str
    SPLIT_LINKER: str
    SPLIT_UNDEF_FUN: str
    SPLIT_UNDEF_SYM: str
    SPLIT_YAML_PATH: str

YAML_EXECUTABLE = ["main.yaml"]
YAML_ENGINE = ["bodyprog.yaml"]

YAML_SCREENS = [
    "screens/b_konami.yaml",
    "screens/stream.yaml",
    "screens/option.yaml",
    "screens/stf_roll.yaml",
    "screens/saveload.yaml"
]
YAML_ITEMS = [
    "items/item_eng.yaml",
    "items/item_ger.yaml",
    "items/item_frn.yaml",
    "items/item_itl.yaml",
    "items/item_spn.yaml"
]

YAML_MAPS = [
    [
        [
            Path("maps", "map0_s00.yaml"),
            Path("maps", "map0_s01.yaml"),
            Path("maps", "map0_s02.yaml")
        ],
        [
            Path("maps", "map0_s10.yaml"),
            Path("maps", "map0_s11.yaml"),
            Path("maps", "map0_s12.yaml")
        ],
        [
            Path("maps", "map0_s20.yaml"),
            Path("maps", "map0_s21.yaml"),
            Path("maps", "map0_s22.yaml")
        ],
        [
            Path("maps", "map0_s30.yaml"),
            Path("maps", "map0_s31.yaml"),
            Path("maps", "map0_s32.yaml")
        ],
        [
            Path("maps", "map0_s40.yaml"),
            Path("maps", "map0_s41.yaml"),
            Path("maps", "map0_s42.yaml")
        ]
    ],
    [
        [
            Path("maps", "map1_s00.yaml"),
            Path("maps", "map1_s01.yaml"),
            Path("maps", "map1_s02.yaml"),
            Path("maps", "map1_s03.yaml"),
            Path("maps", "map1_s04.yaml"),
            Path("maps", "map1_s05.yaml"),
            Path("maps", "map1_s06.yaml")
        ],
        [
            Path("maps", "map1_s10.yaml"),
            Path("maps", "map1_s11.yaml"),
            Path("maps", "map1_s12.yaml"),
            Path("maps", "map1_s13.yaml"),
            Path("maps", "map1_s14.yaml"),
            Path("maps", "map1_s15.yaml"),
            Path("maps", "map1_s16.yaml")
        ],
        [
            Path("maps", "map1_s20.yaml"),
            Path("maps", "map1_s21.yaml"),
            Path("maps", "map1_s22.yaml"),
            Path("maps", "map1_s23.yaml"),
            Path("maps", "map1_s24.yaml"),
            Path("maps", "map1_s25.yaml"),
            Path("maps", "map1_s26.yaml")
        ],
        [
            Path("maps", "map1_s30.yaml"),
            Path("maps", "map1_s31.yaml"),
            Path("maps", "map1_s32.yaml"),
            Path("maps", "map1_s33.yaml"),
            Path("maps", "map1_s34.yaml"),
            Path("maps", "map1_s35.yaml"),
            Path("maps", "map1_s36.yaml")
        ],
        [
            Path("maps", "map1_s40.yaml"),
            Path("maps", "map1_s41.yaml"),
            Path("maps", "map1_s42.yaml"),
            Path("maps", "map1_s43.yaml"),
            Path("maps", "map1_s44.yaml"),
            Path("maps", "map1_s45.yaml"),
            Path("maps", "map1_s46.yaml")
        ]
    ],
    [
        [
            Path("maps", "map2_s00.yaml"),
            Path("maps", "map2_s01.yaml"),
            Path("maps", "map2_s02.yaml"),
            Path("maps", "map2_s03.yaml"),
            Path("maps", "map2_s04.yaml")
        ],
        [
            Path("maps", "map2_s10.yaml"),
            Path("maps", "map2_s11.yaml"),
            Path("maps", "map2_s12.yaml"),
            Path("maps", "map2_s13.yaml"),
            Path("maps", "map2_s14.yaml")
        ],
        [
            Path("maps", "map2_s20.yaml"),
            Path("maps", "map2_s21.yaml"),
            Path("maps", "map2_s22.yaml"),
            Path("maps", "map2_s23.yaml"),
            Path("maps", "map2_s24.yaml")
        ],
        [
            Path("maps", "map2_s30.yaml"),
            Path("maps", "map2_s31.yaml"),
            Path("maps", "map2_s32.yaml"),
            Path("maps", "map2_s33.yaml"),
            Path("maps", "map2_s34.yaml")
        ],
        [
            Path("maps", "map2_s40.yaml"),
            Path("maps", "map2_s41.yaml"),
            Path("maps", "map2_s42.yaml"),
            Path("maps", "map2_s43.yaml"),
            Path("maps", "map2_s44.yaml")
        ]
    ],
    [
        [
            Path("maps", "map3_s00.yaml"),
            Path("maps", "map3_s01.yaml"),
            Path("maps", "map3_s02.yaml"),
            Path("maps", "map3_s03.yaml"),
            Path("maps", "map3_s04.yaml"),
            Path("maps", "map3_s05.yaml"),
            Path("maps", "map3_s06.yaml")
        ],
        [
            Path("maps", "map3_s10.yaml"),
            Path("maps", "map3_s11.yaml"),
            Path("maps", "map3_s12.yaml"),
            Path("maps", "map3_s13.yaml"),
            Path("maps", "map3_s14.yaml"),
            Path("maps", "map3_s15.yaml"),
            Path("maps", "map3_s16.yaml")
        ],
        [
            Path("maps", "map3_s20.yaml"),
            Path("maps", "map3_s21.yaml"),
            Path("maps", "map3_s22.yaml"),
            Path("maps", "map3_s23.yaml"),
            Path("maps", "map3_s24.yaml"),
            Path("maps", "map3_s25.yaml"),
            Path("maps", "map3_s26.yaml")
        ],
        [
            Path("maps", "map3_s30.yaml"),
            Path("maps", "map3_s31.yaml"),
            Path("maps", "map3_s32.yaml"),
            Path("maps", "map3_s33.yaml"),
            Path("maps", "map3_s34.yaml"),
            Path("maps", "map3_s35.yaml"),
            Path("maps", "map3_s36.yaml")
        ],
        [
            Path("maps", "map3_s40.yaml"),
            Path("maps", "map3_s41.yaml"),
            Path("maps", "map3_s42.yaml"),
            Path("maps", "map3_s43.yaml"),
            Path("maps", "map3_s44.yaml"),
            Path("maps", "map3_s45.yaml"),
            Path("maps", "map3_s46.yaml")
        ]
    ],
    [
        [
            Path("maps", "map4_s00.yaml"),
            Path("maps", "map4_s01.yaml"),
            Path("maps", "map4_s02.yaml"),
            Path("maps", "map4_s03.yaml"),
            Path("maps", "map4_s04.yaml"),
            Path("maps", "map4_s05.yaml"),
            Path("maps", "map4_s06.yaml")
        ],
        [
            Path("maps", "map4_s10.yaml"),
            Path("maps", "map4_s11.yaml"),
            Path("maps", "map4_s12.yaml"),
            Path("maps", "map4_s13.yaml"),
            Path("maps", "map4_s14.yaml"),
            Path("maps", "map4_s15.yaml"),
            Path("maps", "map4_s16.yaml")
        ],
        [
            Path("maps", "map4_s20.yaml"),
            Path("maps", "map4_s21.yaml"),
            Path("maps", "map4_s22.yaml"),
            Path("maps", "map4_s23.yaml"),
            Path("maps", "map4_s24.yaml"),
            Path("maps", "map4_s25.yaml"),
            Path("maps", "map4_s26.yaml")
        ],
        [
            Path("maps", "map4_s30.yaml"),
            Path("maps", "map4_s31.yaml"),
            Path("maps", "map4_s32.yaml"),
            Path("maps", "map4_s33.yaml"),
            Path("maps", "map4_s34.yaml"),
            Path("maps", "map4_s35.yaml"),
            Path("maps", "map4_s36.yaml")
        ],
        [
            Path("maps", "map4_s40.yaml"),
            Path("maps", "map4_s41.yaml"),
            Path("maps", "map4_s42.yaml"),
            Path("maps", "map4_s43.yaml"),
            Path("maps", "map4_s44.yaml"),
            Path("maps", "map4_s45.yaml"),
            Path("maps", "map4_s46.yaml")
        ]
    ],
    [
        [
            Path("maps", "map5_s00.yaml"),
            Path("maps", "map5_s01.yaml"),
            Path("maps", "map5_s02.yaml"),
            Path("maps", "map5_s03.yaml")
        ],
        [
            Path("maps", "map5_s10.yaml"),
            Path("maps", "map5_s11.yaml"),
            Path("maps", "map5_s12.yaml"),
            Path("maps", "map5_s13.yaml")
        ],
        [
            Path("maps", "map5_s20.yaml"),
            Path("maps", "map5_s21.yaml"),
            Path("maps", "map5_s22.yaml"),
            Path("maps", "map5_s23.yaml")
        ],
        [
            Path("maps", "map5_s30.yaml"),
            Path("maps", "map5_s31.yaml"),
            Path("maps", "map5_s32.yaml"),
            Path("maps", "map5_s33.yaml")
        ],
        [
            Path("maps", "map5_s40.yaml"),
            Path("maps", "map5_s41.yaml"),
            Path("maps", "map5_s42.yaml"),
            Path("maps", "map5_s43.yaml")
        ]
    ],
    [
        [
            Path("maps", "map6_s00.yaml"),
            Path("maps", "map6_s01.yaml"),
            Path("maps", "map6_s02.yaml"),
            Path("maps", "map6_s03.yaml"),
            Path("maps", "map6_s04.yaml"),
            Path("maps", "map6_s05.yaml")
        ],
        [
            Path("maps", "map6_s10.yaml"),
            Path("maps", "map6_s11.yaml"),
            Path("maps", "map6_s12.yaml"),
            Path("maps", "map6_s13.yaml"),
            Path("maps", "map6_s14.yaml"),
            Path("maps", "map6_s15.yaml")
        ],
        [
            Path("maps", "map6_s20.yaml"),
            Path("maps", "map6_s21.yaml"),
            Path("maps", "map6_s22.yaml"),
            Path("maps", "map6_s23.yaml"),
            Path("maps", "map6_s24.yaml"),
            Path("maps", "map6_s25.yaml")
        ],
        [
            Path("maps", "map6_s30.yaml"),
            Path("maps", "map6_s31.yaml"),
            Path("maps", "map6_s32.yaml"),
            Path("maps", "map6_s33.yaml"),
            Path("maps", "map6_s34.yaml"),
            Path("maps", "map6_s35.yaml")
        ],
        [
            Path("maps", "map6_s40.yaml"),
            Path("maps", "map6_s41.yaml"),
            Path("maps", "map6_s42.yaml"),
            Path("maps", "map6_s43.yaml"),
            Path("maps", "map6_s44.yaml"),
            Path("maps", "map6_s45.yaml")
        ]
    ],
    [
        [
            Path("maps", "map7_s00.yaml"),
            Path("maps", "map7_s01.yaml"),
            Path("maps", "map7_s02.yaml"),
            Path("maps", "map7_s03.yaml")
        ],
        [
            Path("maps", "map7_s10.yaml"),
            Path("maps", "map7_s11.yaml"),
            Path("maps", "map7_s12.yaml"),
            Path("maps", "map7_s13.yaml")
        ],
        [
            Path("maps", "map7_s20.yaml"),
            Path("maps", "map7_s21.yaml"),
            Path("maps", "map7_s22.yaml"),
            Path("maps", "map7_s23.yaml")
        ],
        [
            Path("maps", "map7_s30.yaml"),
            Path("maps", "map7_s31.yaml"),
            Path("maps", "map7_s32.yaml"),
            Path("maps", "map7_s33.yaml")
        ],
        [
            Path("maps", "map7_s40.yaml"),
            Path("maps", "map7_s41.yaml"),
            Path("maps", "map7_s42.yaml"),
            Path("maps", "map7_s43.yaml")
        ]
    ]
]

# OS specific
if sys.platform in ["linux", 'linux2']:
    GAMEFILE_EXTENSION = "."
    EXE = ""
elif sys.platform == "win32":
    GAMEFILE_EXTENSION = ""
    EXE = ".exe"

# Directories
ASSETS_DIR    = "assets"
ASM_DIR       = "asm"
LINKER_DIR    = "linkers"
EXPECTED_DIR  = Path("expected")
CONFIG_DIR    = "configs"
TOOLS_DIR     = Path("tools")
ROM_DIR       = Path("rom")
BUILD_DIR     = "build"
SRC_DIR       = "src"
PERMUTER_DIR  = "permuter"
WIN_TOOLS_DIR = TOOLS_DIR / "win-build"


WIN_CC    = str( WIN_TOOLS_DIR / "gcc-psx" / "cc1psx.exe")
WIN_CC272 = str( WIN_TOOLS_DIR / "gcc-2.7.2-win" / "cc1psx.exe")

LIN_CC    = str(TOOLS_DIR / "gcc-2.8.1-psx" / "cc1")
LIN_CC272 = str(TOOLS_DIR / "gcc-2.7.2-cdk" / "cc1")

# Tools and sub-directories

if sys.platform in ["linux", 'linux2']:
    PYTHON = "python3"
    CROSS  = "mips-linux-gnu"
    CC     = LIN_CC
    CC272  = LIN_CC272
    CPP    = f"{CROSS}-cpp"
    ICONV  = f"{PYTHON} {str(TOOLS_DIR / "iconv_sjis_wrapper.py")}"
elif sys.platform == "win32":
    PYTHON = "python"
    CROSS  = str( WIN_TOOLS_DIR / "binutils" / "mips-linux-gnu")
    CPP    = str( WIN_TOOLS_DIR / "gcc-win" / "bin" / "gcc.exe")
    CC     = WIN_CC
    CC272  = WIN_CC272
    ICONV  = str( WIN_TOOLS_DIR / "iconv" / "iconv.bat")


GAMEFILE_SILENT = f"SILENT{GAMEFILE_EXTENSION}"
GAMEFILE_HILL = f"HILL{GAMEFILE_EXTENSION}"

IMAGE_DIR   = ROM_DIR   / "image"
OBJDIFF_DIR = TOOLS_DIR / "objdiff"
PSXISO_DIR  = TOOLS_DIR / "psxiso"


MASPSX            = f"{PYTHON} { str( TOOLS_DIR / "maspsx" / "maspsx.py" ) }"
AS                = f"{CROSS}-as{EXE}"
LD                = f"{CROSS}-ld{EXE}"
OBJCOPY           = f"{CROSS}-objcopy{EXE}"
OBJDUMP           = f"{CROSS}-objdump{EXE}"
OBJDIFF           = str(OBJDIFF_DIR / f"objdiff{EXE}")
OBJDIFF_GENSCRIPT = str(OBJDIFF_DIR / "objdiff_generate.py")
PSYLINK_COMMONS   = str(TOOLS_DIR / "psylink_commons.py")
POSTBUILD         = f"{PYTHON} { str( TOOLS_DIR / "postbuild.py" ) }"
DUMPSXISO         = str(PSXISO_DIR / f"dumpsxiso{EXE}")


# Compilation flags (General)
INCLUDE_FLAGS   = f"-Iinclude -I {BUILD_DIR} -Iinclude/psyq -Iinclude/decomp"
OPT_FLAGS       = "-O2"
ENDIAN          = "-EL"
DL_EXE_FLAGS    = "-G8"
DL_OVL_FLAGS    = "-G0"

# Compilation flags (Tool specific)
# Note - MASPSX:
# Some files from SD library requires additional flags and currently only a few overlays uses `COMMON` segment.
# See `ninja_setup_list_add_source`.
CPP_FLAGS = f"{INCLUDE_FLAGS} -D_LANGUAGE_C -DUSE_INCLUDE_ASM -P -MMD -MP -undef -Wall -lang-c -nostdinc"
if sys.platform == "linux" or sys.platform == "linux2":
    ICONV_FLAGS = f"-f UTF-8 -t $FORMAT $in -o $out"
elif sys.platform == "win32":
    CPP_FLAGS = f"{CPP_FLAGS} -E"
    ICONV_FLAGS = f"$in $out"
MASPSX_VER    = "2.77"
MASPSX_FLAGS  = f"--gnu-as-path {AS} --run-assembler"
CC_FLAGS      = f"{OPT_FLAGS} -mips1 -mcpu=3000 -w -funsigned-char -fpeephole -ffunction-cse -fpcc-struct-return -fcommon -fverbose-asm -msoft-float -mgas -fgnu-linker -quiet"
AS_FLAGS      = f"{ENDIAN} {INCLUDE_FLAGS} {OPT_FLAGS} -march=r3000 -mtune=r3000 -no-pad-sections"
OBJDUMP_FLAGS = f"--disassemble-all --reloc --disassemble-zeroes -Mreg-names=32"

TARGETS_POSTBUILD = ["main", "bodyprog", "screens/b_konami", "screens/stf_roll", "screens/stream", "screens/option", "maps/map3_s02", "maps/map3_s06", "maps/map4_s05", "maps/map5_s01", "maps/map6_s01", "maps/map1_s04", "maps/map4_s00", "maps/map4_s06", "maps/map6_s05", "maps/map2_s03"]

TARGETS_COMMON = ["bodyprog", "screens/stf_roll"]

def ninja_setup_list_add_source(target_path: str, source_path: str, ninjaFile, objdiff_file, non_matching_enabled: bool, game_version: str, comm_enabled: bool = False, lang_id: int = 0):
    
    skipAsm   = False
    src_path  = Path(source_path)
    src_file  = src_path.name
    trgt_path = Path(target_path)
    
    isMain    = True if src_path.is_relative_to(Path(SRC_DIR, "main"))                else False
    isMap     = True if src_path.is_relative_to(Path(SRC_DIR, "maps"))                else False
    islibkPad = True if src_path.is_relative_to(Path(SRC_DIR, "bodyprog", "libkpad")) else False
    isScreen  = True if src_path.is_relative_to(Path(SRC_DIR, "screens"))             else False
    langsStr  = ["ENG", "GER", "FRN", "SPN", "ITL"]
    
    if isMap:
        map      = (re.search(r"map\d_s\d\d", source_path)[0]).upper()
        mapFlag  = f"-D{map}"
        if game_version == "EUR":
            langFlag = f"-DLANG_{langsStr[lang_id]}"
    
    if objdiff_file != None:
        skipAsm = True
        non_matching_enabled = True
        
        source_target_path = Path(ASM_DIR, game_version, src_path.relative_to(SRC_DIR, walk_up=True).with_suffix(".s"))
        
        if isMap and game_version == "EUR" and lang_id != 0:
            expected_path = str(Path(EXPECTED_DIR, game_version, trgt_path.relative_to(Path(BUILD_DIR, game_version), walk_up=True).with_suffix(".s.o")))
        else:
            expected_path = str(Path(EXPECTED_DIR, game_version, trgt_path.relative_to(Path(BUILD_DIR, game_version, SRC_DIR), walk_up=True).with_suffix(".s.o")))
        
        if src_path.exists() and source_target_path.exists():
            objdiff_file.build(outputs=expected_path, rule="as", inputs=str(source_target_path),
                variables={
                    "DLFLAG": DL_EXE_FLAGS if isMain else DL_OVL_FLAGS
                }
            )
        
        else:
            return
        
    
    # ////////////////////////////////
    # PRE-PROCESSOR RULES
    # ////////////////////////////////
    
    # Checks:
    # - Enable specific map flags
    # - `SKIP_ASM` and `NON_MATCHING` flags
    ninjaFile.build(
        outputs=f"{target_path}.i", rule="cpp", inputs=source_path,
        variables={
            "VERSION":         f"-DVER_{game_version}",
            "LANG":            langFlag         if isMap and game_version == "EUR" else None,
            "MAPIDFLAG":       mapFlag          if isMap                           else None,
            "SKIPASMFLAG":     "-DSKIP_ASM"     if skipAsm                         else None,
            "NONMATCHINGFLAG": "-DNON_MATCHING" if non_matching_enabled            else None
        }
    )    
    
    # ////////////////////////////////
    # COMPILER RULES
    # ////////////////////////////////
    
    # Checks:
    # - Enables `SHIFT-JIS` or `ISO-8859-1` (for PAL release) conversion (excepting for `memcard.c`)
    # - Assign proper DL flag for the executable or the overlays
    # - Assign proper compiler version for the `libkpad` compilation
    ninjaFile.build(
        outputs=f"{target_path}.sjis.i", rule="iconv", inputs=f"{target_path}.i", implicit=f"{target_path}.i",
        variables={
            "FORMAT": "ISO-8859-1" if game_version == "EUR" and src_file != "memcard.c" else "SHIFT-JIS"
        }
    )
    ninjaFile.build(
        outputs=f"{target_path}.c.s", rule="cc" if islibkPad == False else "cc272", inputs=f"{target_path}.sjis.i", implicit=f"{target_path}.sjis.i",
        variables={
            "DLFLAG": DL_OVL_FLAGS if isMain == False and islibkPad == False else DL_EXE_FLAGS
        }
    )
    
    
    
    # ////////////////////////////////
    # ASSEMBLER RULES
    # ////////////////////////////////
    
    # Checks:
    # Enables `--expand-div` for `smf_io` or `smf_mid`
    # Assign proper DL flag for the executable or the overlays
    # Assign proper assembler version for the `libkpad` compilation
    ninjaFile.build(
        outputs=f"{target_path}.c.o", rule="maspsx", inputs=f"{target_path}.c.s", implicit=f"{target_path}.c.s",
        variables={
            "EXPANDIVFLAG": "--expand-div"       if src_file == "smf_mid.c" or src_file == "smf_io.c" else None,
            "DLFLAG":       DL_OVL_FLAGS         if isMain == False and islibkPad == False            else DL_EXE_FLAGS,
            "MASPSXVER":    MASPSX_VER           if islibkPad == False                                else "2.67",
            "COMMFLAG":     "--use-comm-section" if comm_enabled                                      else ""
        }
    )
    
    
    if objdiff_file != None:
        return expected_path

def ninja_write_rules(rulesNinjaName: str, gameVer: str):    
    
    ninjaRulesFile = ninja_syntax.Writer(open(rulesNinjaName, "w", encoding="utf-8"), width=9999)
    
    ninjaRulesFile.rule(
        "as", description="as $in",
        command=f"{AS} {AS_FLAGS} $DLFLAG -o $out $in"
    )

    ninjaRulesFile.rule(
        "cc", description="cc $in",
        command=f"{CC} {CC_FLAGS} $DLFLAG -o $out $in",
    )
    
    ninjaRulesFile.rule(
        "cc272", description="cc272 $in",
        command=f"{CC272} {CC_FLAGS} $DLFLAG -o $out $in",
    )
    
    ninjaRulesFile.rule(
        "cpp", description="cpp $in",
        command=f"{CPP} -P -MMD -MP -MT $out -MF $out.d {CPP_FLAGS} $LANG $VERSION $MAPIDFLAG $SKIPASMFLAG $NONMATCHINGFLAG -o $out $in",
        depfile="$out.d"
    )

    ninjaRulesFile.rule(
        "iconv", description="iconv $in",
        command=f"{ICONV} {ICONV_FLAGS}",
    )

    ninjaRulesFile.rule(
        "objdump", description="objdump $in",
        command=f"{OBJDUMP} {OBJDUMP_FLAGS} $in > $out",
    )

    ninjaRulesFile.rule(
        "maspsx", description="maspsx $in",
        command=f"{MASPSX} {MASPSX_FLAGS} --aspsx-version=$MASPSXVER $EXPANDIVFLAG {AS_FLAGS} $COMMFLAG $DLFLAG -o $out $in",
    )
    
    ninjaRulesFile.rule(
        "ld", description="link $out",
        command=f"{LD} {ENDIAN} {OPT_FLAGS} -nostdlib --no-check-sections -r -b binary -o $out $in",
    )
    
    ninjaRulesFile.rule(
        "elf", description="elf $out",
        command=f"{LD} {ENDIAN} {OPT_FLAGS} -nostdlib --no-check-sections -Map $out.map -T $in -T $undef_sym_path -T $undef_fun_path -T {CONFIG_DIR}/{gameVer}/lib_externs.ld -o $out",
    )
    
    ninjaRulesFile.rule(
        "objcopy", description="objcopy $out",
        command=f"{OBJCOPY} -O binary $in $out",
    )
    
    if sys.platform == "linux" or sys.platform == "linux2":
        ninjaRulesFile.rule(
            "sha256sum", description="checksum",
            command=f"sha256sum --ignore-missing --check $in",
        )
    elif sys.platform == "win32":
        ninjaRulesFile.rule(
            "sha256sum", description="checksum",
            command=f"cmd.exe /c {TOOLS_DIR}\\sha256sum.bat $in",
        )
    
    ninjaRulesFile.rule(
        "postbuild", description="postbuild script $in",
        command=f"{POSTBUILD} $TARGET",
    )
    
    ninjaRulesFile.rule(
        "psylink_commons", description="psylink_commons $in",
        command=f"{PYTHON} {PSYLINK_COMMONS} --yaml $YAML $in $out $OBJS",
    )
    
    ninjaRulesFile.rule(
        "objdiff-config", description="objdiff-config",
        command=f"{PYTHON} {OBJDIFF_GENSCRIPT} --ninja $in $version",
    )

def ninja_build(split_entries, game_version: str, objdiff_mode: bool, skip_checksum: bool, non_matching: bool):
    
    elfBuildRequirements = []
    entriesPaths         = []
    commObjs             = []
    
    checksumBuildRequirements = []
    objdiffConfigRequirements = []
    
    rulesNinja = "rules.ninja"
    
    ninja_write_rules(rulesNinja, game_version)
    
    if objdiff_mode:
        ninjaFile            = ninja_syntax.Writer(open("matching.ninja", "w", encoding="utf-8"), width=9999)
        
        ninjaDiffFile        = ninja_syntax.Writer(open("objdiff.ninja", "w", encoding="utf-8"), width=9999)
        ninjaDiffFile.include(rulesNinja)
        
        ninjaNonmatchingFile = ninja_syntax.Writer(open("build.ninja", "w", encoding="utf-8"), width=9999)
        ninjaNonmatchingFile.include(rulesNinja)
    else:
        ninjaFile = ninja_syntax.Writer(open("build.ninja", "w", encoding="utf-8"), width=9999)
    
    ninjaFile.include(rulesNinja)
    
    
    
    for splitConfig in split_entries:
        fixCOMM = False
        
        if "MAP" in splitConfig.SPLIT_BASENAME and game_version == "EUR":
            mapLangIdx = int(splitConfig.SPLIT_BASENAME[-6:-5])
        else:
            mapLangIdx = 0
        
        for target in TARGETS_COMMON:
            
            if target in splitConfig.SPLIT_SRC and "items" not in splitConfig.SPLIT_SRC:
                fixCOMM = True
        
        for splitEntry in splitConfig.SPLIT_ENTRIES:
            
                
            for entry in splitEntry:
                seg = entry.segment
                
                if entry.object_path is None:
                    continue
                
                if seg.type[0] == ".":
                    continue
                
                sourcePath = str(entry.src_paths[0])
                targetPath = str(entry.object_path)
                
                match seg.type:
                    case "asm" | "data" | "sdata" | "bss" | "sbss" | "rodata" | "header" | "hasm":
                        ninjaFile.build(
                            outputs=targetPath,
                            rule="as",
                            inputs=sourcePath,
                            variables={ "DLFLAG": DL_OVL_FLAGS if splitConfig.SPLIT_BASENAME == "main" else DL_EXE_FLAGS }
                        )
                        
                    case "c":
                        targetPathNoExt = targetPath.removesuffix(".c.o")
                        ninja_setup_list_add_source(targetPathNoExt, sourcePath, ninjaFile, None, non_matching, game_version, fixCOMM, mapLangIdx)
                        
                        commObjs.append(targetPath)
                        
                        if objdiff_mode:
                            reqObj = ninja_setup_list_add_source(targetPathNoExt, sourcePath, ninjaNonmatchingFile, ninjaDiffFile, True, game_version, False, mapLangIdx)
                            if reqObj != None:
                                objdiffConfigRequirements.append(reqObj)
                    case "bin":
                        ninjaFile.build(outputs=targetPath, rule="ld", inputs=sourcePath)
                    case "lib" | "o":
                        """Did you know that Silent Hill: Homecoming was meant to
                        have a section where Alex would have to go through a forest
                        and there he would have crossed a hunter that would be
                        trying to kill him, but due lack of direction the whole
                        section was scrapped and the hunter model was repurpose for
                        Travis Grady"""
                        continue
                    case _:
                        print(f"ERROR: Unsupported build segment type {seg.type}")
                        sys.exit(1)
                
                
                elfBuildRequirements.append(targetPath)
        
        output = Path(BUILD_DIR, game_version, "out")
        
        match splitConfig.SPLIT_BASENAME:
            case "BODYPROG.BIN" | "B_KONAMI.BIN":
                output = output / "1ST" / splitConfig.SPLIT_BASENAME
            case "main":
                output = output / RELEASES[game_version]["EXE"]
            case _:
                if game_version == "EUR":
                    
                    match mapLangIdx:
                        case 0:
                            output = output / "VIN" / splitConfig.SPLIT_BASENAME
                        case _:
                            output = output / f"VIN{mapLangIdx+1}" / splitConfig.SPLIT_BASENAME
                    
                else:
                    output = output / "VIN" / splitConfig.SPLIT_BASENAME
        
        output = str(output)
        
        if fixCOMM:
            finallink = str(Path(BUILD_DIR, game_version, LINKER_DIR,) / Path(splitConfig.SPLIT_LINKER).relative_to(Path(LINKER_DIR, game_version)))
            ninjaFile.build(
                outputs=finallink,
                rule="psylink_commons",
                inputs=splitConfig.SPLIT_LINKER,
                implicit=commObjs,
                variables={
                    "YAML": splitConfig.SPLIT_YAML_PATH,
                    "OBJS": commObjs
                }
            )
        else:
            finallink = str(splitConfig.SPLIT_LINKER)
        
        ninjaFile.build(
            outputs=f"{output}.elf",
            rule="elf",
            inputs=finallink,
            variables={
                "undef_sym_path": splitConfig.SPLIT_UNDEF_SYM,
                "undef_fun_path": splitConfig.SPLIT_UNDEF_FUN
            },
            implicit=elfBuildRequirements
        )
        ninjaFile.build(
            outputs=output,
            rule="objcopy",
            inputs=f"{output}.elf",
            implicit=f"{output}.elf"
        )
        
        var = False
        for target in TARGETS_POSTBUILD:
            
            if target in splitConfig.SPLIT_SRC:
                ninjaFile.build(
                    outputs=f"{output}.fix",
                    rule="postbuild",
                    inputs=output,
                    implicit=output,
                    variables={
                        "TARGET": target
                    }
                )
                checksumBuildRequirements.append(f"{output}.fix")
                var=True
                break
        
        if var == False:
            checksumBuildRequirements.append(output)
    
    if objdiff_mode:
        ninjaDiffFile.build(outputs=str(EXPECTED_DIR / game_version / "objdiff.ok"), rule="objdiff-config", inputs=str(OBJDIFF_DIR / "config-retail.yaml"),
        variables={ "version": game_version }, implicit=objdiffConfigRequirements)
    
    if skip_checksum != True:
        if sys.platform == "linux" or sys.platform == "linux2":
            checksumTarget = f"{CONFIG_DIR}/{game_version}/checksum.sha"
        elif sys.platform == "win32":
            checksumTarget = f"{CONFIG_DIR}/{game_version}"
        
        ninjaFile.build(
            outputs=f"{BUILD_DIR}/{game_version}/out/checksum.ok",
            rule="sha256sum",
            inputs=checksumTarget,
            implicit=checksumBuildRequirements
        )

def clean_working_files(clean_work_files: bool, clean_target_files: bool):
    shutil.rmtree(BUILD_DIR, ignore_errors=True)
    shutil.rmtree(PERMUTER_DIR, ignore_errors=True)
    if os.path.exists(".splache"):
        os.remove(".splache")

    if clean_work_files:
        if os.path.exists("build.ninja"):
            os.remove("build.ninja")
        if os.path.exists("matching.ninja"):
            os.remove("matching.ninja")
        if os.path.exists("objdiff.ninja"):
            os.remove("objdiff.ninja")
        if os.path.exists("rules.ninja"):
            os.remove("rules.ninja")
        if os.path.exists(".ninja_log"):
            os.remove(".ninja_log")
        shutil.rmtree(ASM_DIR, ignore_errors=True)
        shutil.rmtree(LINKER_DIR, ignore_errors=True)
        
    if clean_target_files:
        shutil.rmtree(str(EXPECTED_DIR), ignore_errors=True)

def extract_files(version: str):
    print(f"Extracting files for version {version}")
    
    targetAssetsPath = Path(ASSETS_DIR, version)
    targetRomPath    = Path(ROM_DIR, version)
    
    targetAssets = str(targetAssetsPath)
    targetRom    = str(targetRomPath)
    
    shutil.rmtree(targetAssets, ignore_errors=True)
    shutil.rmtree(targetRom, ignore_errors=True)
    
    
    dumpsxisoFlags = f"-x {targetRom} -s {str(targetRomPath / "layout.xml")} {str(Path(IMAGE_DIR, f"{RELEASES[version]["SER"]}.bin"))}"

    os.system(f"{DUMPSXISO} {dumpsxisoFlags}")
    subprocess.call([PYTHON, str(TOOLS_DIR / "silentassets" / "extract.py"),
    "-exe", f"{targetRom}/{RELEASES[version]["EXE"]}",
    "-fs", f"{targetRom}/{GAMEFILE_SILENT}",
    "-fh", f"{targetRom}/{GAMEFILE_HILL}",
    targetAssets])

def splat_generate(info):
    if info[1] == True:
        subprocess.call(["splat", "split", "--disassemble-all", "--make-full-disasm-for-code", info[0]])
    else:
        subprocess.call(["splat", "split", "--disassemble-all", info[0]])

def main():
    parser = argparse.ArgumentParser(description="Configure the project")
    parser.add_argument(
        "-iso_e", "--iso_extract",
        help="Extract game files (Use -ver/--game_version to extract files from a specific version)",
        action="store_true"
    )
    parser.add_argument(
        "-diff", "--objdiff_config",
        help="Builds setup for Objdiff",
        action="store_true"
    )
    parser.add_argument(
        "-ver", "--game_version",
        help="Extract and work under a specific version of the game",
        type=str,
        default="USA"
    )
    parser.add_argument(
        "-set", "--setup",
        help="Setup individual overlays and/or the executable only (Not usable if -s/--shiftable is used)",
        action="extend",
        nargs="+",
        type=str
    )
    parser.add_argument(
        "-sc", "--skip_checksum",
        help="Skip checksum",
        action="store_true"
    )
    if sys.platform in ["linux", 'linux2']:
        parser.add_argument(
            "-win", "--windows_compiler",
            help="Use Windows compiler in Linux",
            action="store_true"
        )
    parser.add_argument(
        "-nm", "--non_matching",
        help="Compile functions labeled as Non Matching",
        action="store_true"
    )
    
    #parser.add_argument(
    #    "-s", "--shiftable",
    #    help="Compile build as shiftable (NOT IMPLEMENTED nor expect it soon :p)",
    #    action="store_true"
    #)
    parser.add_argument(
        "-j", "--jobs",
        help="Multithreads",
        type=int,
        default=1
    )
    args = parser.parse_args()

    skipChecksumOption    = args.skip_checksum or False
    objdiffConfigOption   = args.objdiff_config or False
    nonMatchingOption     = args.non_matching or False
    #shiftableEnabled      = args.shiftable or False
    threads               = args.jobs
    gameVersionSel        = None
    yamlsPaths            = []
    splitsYamlInfo        = []
    
    for rel in RELEASES:
        if args.game_version.upper() == rel:
            print(f"Version selected: {rel}")
            gameVersionSel = rel
            break
    
    if gameVersionSel == None:
        print("Version not supported.")
        sys.exit(1)
    
    if args.iso_extract:
        extract_files(gameVersionSel)
        return
    
    if sys.platform in ["linux", "linux2"]:
        if args.windows_compiler:
            global CC272
            global CC
            
            CC    = f"TMPDIR={"/tmp/"} {str(Path(TOOLS_DIR, "wibo"))} {WIN_CC}"
            CC272 = f"TMPDIR={"/tmp/"} {str(Path(TOOLS_DIR, "wibo"))} {WIN_CC272}"
    
    if args.setup == None: #or shiftableEnabled == True:
        yamlsPaths.extend(YAML_EXECUTABLE)
        yamlsPaths.extend(YAML_ENGINE)
        yamlsPaths.extend(YAML_SCREENS)
        if gameVersionSel == "EUR":
            yamlsPaths.extend(YAML_ITEMS)
            for maps in YAML_MAPS:
                for yamls_lang_maps in maps:
                    yamlsPaths.extend(yamls_lang_maps)
        else:            
            for maps in YAML_MAPS:
                yamlsPaths.extend(maps[0])
    else:
        for bins in args.setup:
            lowerBinName = bins.lower()
            match lowerBinName:
                case "exe":
                    yamlsPaths.extend(YAML_EXECUTABLE)
                case "eng" | "bod":
                    yamlsPaths.extend(YAML_ENGINE)
                case "bko":
                    yamlsPaths.extend([YAML_SCREENS[0]])
                case "fmv" | "str":
                    yamlsPaths.extend([YAML_SCREENS[1]])
                case "opt":
                    yamlsPaths.extend([YAML_SCREENS[2]])
                case "cre" | "stf":
                    yamlsPaths.extend([YAML_SCREENS[3]])
                case "sav":
                    yamlsPaths.extend([YAML_SCREENS[4]])
                case "scr":
                    yamlsPaths.extend(YAML_SCREENS)
                case "itm":
                    if gameVersionSel == "EUR":
                        yamlsPaths.extend(YAML_ITEMS)
                    else:
                        print("ITEM overlays are only available for the European release.")
                case "map" | "mxx":
                    
                    if gameVersionSel == "EUR":
                        yamlsPaths.extend(YAML_ITEMS)
                        for maps in YAML_MAPS:
                            for yamls_lang_maps in maps:
                                yamlsPaths.extend(yamls_lang_maps)
                    else:
                        for maps in YAML_MAPS:
                            yamlsPaths.extend(maps[0])
                    
                case _:
                    try:
                        if re.match(r"m\d\d", lowerBinName):
                            
                            mapSecIdx = int(lowerBinName[1])
                            mapIdx = int(lowerBinName[2])
                            if gameVersionSel == "EUR":
                                for maps in YAML_MAPS[mapSecIdx]:
                                    yamlsPaths.append(maps[mapIdx])
                            else:
                                yamlsPaths.append(YAML_MAPS[mapSecIdx][0][mapIdx])
                            
                        elif re.match(r"m\dx", lowerBinName):
                            
                            mapIdx = int(lowerBinName[1])
                            
                            if gameVersionSel == "EUR":
                                for maps in YAML_MAPS[mapIdx]:
                                    yamlsPaths.extend(maps)
                            else:
                                yamlsPaths.extend(YAML_MAPS[mapIdx][0])
                            
                        else:
                            print("No recognizable overlay has been assigned.")
                            sys.exit(1)
                    except:
                        print("Overlay(s) not found.")
                        sys.exit(1)
    
    print("Cleaning compilation files")
    clean_working_files(False, objdiffConfigOption)
    
    splat_args = []
    
    # Generate splits.
    for yaml in yamlsPaths:
        splat_args.append([str(Path(CONFIG_DIR, gameVersionSel, yaml)), objdiffConfigOption])
    
    with con_fut.ThreadPoolExecutor(max_workers=threads) as tasks:
        tasks.map(splat_generate, splat_args)
    
    # Get YAML data.
    for yaml in yamlsPaths:
        configPath = Path(CONFIG_DIR, gameVersionSel, yaml)
        splitInfo = split_info.load([configPath])
        
        splitsEntries = []
        for segments in split.initialize_segments(splitInfo["segments"]):
            splitsEntries.extend(segments.get_linker_entries())
        
        splitsYamlInfo.append(YAML_INFO([splitsEntries],
        splitInfo["options"]["basename"],
        splitInfo["options"]["src_path"],
        splitInfo["options"]["ld_script_path"],
        splitInfo["options"]["undefined_funcs_auto_path"],
        splitInfo["options"]["undefined_syms_auto_path"],
        str(configPath)))
    
    ninja_build(splitsYamlInfo, gameVersionSel, objdiffConfigOption, skipChecksumOption, nonMatchingOption)
    
    if objdiffConfigOption:
        subprocess.call([PYTHON, "-m", "ninja", "-f", "objdiff.ninja"])
        

if __name__ == "__main__":
    main()
