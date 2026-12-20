import argparse
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List
import threading

import splat.scripts.split as split
import splat.util.conf as split_info
from ninja import ninja_syntax

if sys.platform in ["linux", 'linux2']:
    GAMEFILE_EXTENSION = "."
elif sys.platform == "win32":
    GAMEFILE_EXTENSION = ""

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

YALM_PATHS = {
    "EXE" : "main.yaml",
    "BOD" : "bodyprog.yaml",
    "SCR" : [
        "screens/b_konami.yaml",
        "screens/stream.yaml",
        "screens/option.yaml",
        "screens/stf_roll.yaml",
        "screens/saveload.yaml"
    ],
    "MAP" : {
        "MX0" : [
            "maps/map0_s00.yaml",
            "maps/map0_s01.yaml",
            "maps/map0_s02.yaml"
        ],
        "MX1" : [
            "maps/map1_s00.yaml",
            "maps/map1_s01.yaml",
            "maps/map1_s02.yaml",
            "maps/map1_s03.yaml",
            "maps/map1_s04.yaml",
            "maps/map1_s05.yaml",
            "maps/map1_s06.yaml"
        ],
        "MX2" : [
            "maps/map2_s00.yaml",
            "maps/map2_s01.yaml",
            "maps/map2_s02.yaml",
            "maps/map2_s03.yaml",
            "maps/map2_s04.yaml"
        ],
        "MX3" : [
            "maps/map3_s00.yaml",
            "maps/map3_s01.yaml",
            "maps/map3_s02.yaml",
            "maps/map3_s03.yaml",
            "maps/map3_s04.yaml",
            "maps/map3_s05.yaml",
            "maps/map3_s06.yaml"
        ],
        "MX4" : [
            "maps/map4_s00.yaml",
            "maps/map4_s01.yaml",
            "maps/map4_s02.yaml",
            "maps/map4_s03.yaml",
            "maps/map4_s04.yaml",
            "maps/map4_s05.yaml",
            "maps/map4_s06.yaml"
        ],
        "MX5" : [
            "maps/map5_s00.yaml",
            "maps/map5_s01.yaml",
            "maps/map5_s02.yaml",
            "maps/map5_s03.yaml"
        ],
        "MX6" : [
            "maps/map6_s00.yaml",
            "maps/map6_s01.yaml",
            "maps/map6_s02.yaml",
            "maps/map6_s03.yaml",
            "maps/map6_s04.yaml",
            "maps/map6_s05.yaml"
        ],
        "MX7" : [
            "maps/map7_s00.yaml",
            "maps/map7_s01.yaml",
            "maps/map7_s02.yaml",
            "maps/map7_s03.yaml"
        ]
    },
    "ITM" : [
        "items/item_eng.yaml",
        "items/item_ger.yaml",
        "items/item_frn.yaml",
        "items/item_itl.yaml",
        "items/item_spn.yaml"
    ]
}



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
YAML_MAPS_0 = [
    "maps/map0_s00.yaml",
    "maps/map0_s01.yaml",
    "maps/map0_s02.yaml"
]
YAML_MAPS_1 = [
    "maps/map1_s00.yaml",
    "maps/map1_s01.yaml",
    "maps/map1_s02.yaml",
    "maps/map1_s03.yaml",
    "maps/map1_s04.yaml",
    "maps/map1_s05.yaml",
    "maps/map1_s06.yaml"
]
YAML_MAPS_2 = [
    "maps/map2_s00.yaml",
    "maps/map2_s01.yaml",
    "maps/map2_s02.yaml",
    "maps/map2_s03.yaml",
    "maps/map2_s04.yaml"
]
YAML_MAPS_3 = [
    "maps/map3_s00.yaml",
    "maps/map3_s01.yaml",
    "maps/map3_s02.yaml",
    "maps/map3_s03.yaml",
    "maps/map3_s04.yaml",
    "maps/map3_s05.yaml",
    "maps/map3_s06.yaml"
]
YAML_MAPS_4 = [
    "maps/map4_s00.yaml",
    "maps/map4_s01.yaml",
    "maps/map4_s02.yaml",
    "maps/map4_s03.yaml",
    "maps/map4_s04.yaml",
    "maps/map4_s05.yaml",
    "maps/map4_s06.yaml"
]
YAML_MAPS_5 = [
    "maps/map5_s00.yaml",
    "maps/map5_s01.yaml",
    "maps/map5_s02.yaml",
    "maps/map5_s03.yaml"
]
YAML_MAPS_6 = [
    "maps/map6_s00.yaml",
    "maps/map6_s01.yaml",
    "maps/map6_s02.yaml",
    "maps/map6_s03.yaml",
    "maps/map6_s04.yaml",
    "maps/map6_s05.yaml"
]
YAML_MAPS_7 = [
    "maps/map7_s00.yaml",
    "maps/map7_s01.yaml",
    "maps/map7_s02.yaml",
    "maps/map7_s03.yaml"
]

GAMEFILE_SILENT = f"SILENT{GAMEFILE_EXTENSION}"
GAMEFILE_HILL = f"HILL{GAMEFILE_EXTENSION}"

# Directories
ASSETS_DIR   = "assets"
ASM_DIR      = "asm"
LINKER_DIR   = "linkers"
EXPECTED_DIR = "expected"
CONFIG_DIR   = "configs"
TOOLS_DIR    = "tools"
ROM_DIR      = "rom"
BUILD_DIR    = "build"
PERMUTER_DIR = "permuter"

# Sub-directories
if sys.platform == "linux" or sys.platform == "linux2":
    IMAGE_DIR   = f"{ROM_DIR}/image"
    OBJDIFF_DIR = f"{TOOLS_DIR}/objdiff"
    PSXISO_DIR  = f"{TOOLS_DIR}/psxiso"
elif sys.platform == "win32":
    IMAGE_DIR   = f"{ROM_DIR}\\image"
    OBJDIFF_DIR = f"{TOOLS_DIR}\\objdiff"
    PSXISO_DIR  = f"{TOOLS_DIR}\\psxiso"

# Tooling Paths
if sys.platform == "win32":
    PYTHON = "python"
else:
    PYTHON = "python3"
MASPSX = f"{PYTHON} tools/maspsx/maspsx.py"
if sys.platform == "linux" or sys.platform == "linux2":
    CROSS             = "mips-linux-gnu"
    AS                = f"{CROSS}-as"
    LD                = f"{CROSS}-ld"
    OBJCOPY           = f"{CROSS}-objcopy"
    OBJDUMP           = f"{CROSS}-objdump"
    CPP               = f"{CROSS}-cpp"
    CC                = f"{TOOLS_DIR}/gcc-2.8.1-psx/cc1"
    CC272             = f"{TOOLS_DIR}/gcc-2.7.2-cdk/cc1"
    OBJDIFF           = f"{OBJDIFF_DIR}/objdiff"
    OBJDIFF_GENSCRIPT = f"{OBJDIFF_DIR}/objdiff_generate.py"
    POSTBUILD         = f"{PYTHON} {TOOLS_DIR}/postbuild.py"
    DUMPSXISO         = f"{PSXISO_DIR}/dumpsxiso"
    ICONV             = f"{PYTHON} {TOOLS_DIR}/iconv_sjis_wrapper.py"
elif sys.platform == "win32":
    CROSS             = f"{TOOLS_DIR}/win-build/binutils/mips-linux-gnu"
    AS                = f"{CROSS}-as.exe"
    LD                = f"{CROSS}-ld.exe"
    OBJCOPY           = f"{CROSS}-objcopy.exe"
    OBJDUMP           = f"{CROSS}-objdump.exe"
    CPP               = f"{TOOLS_DIR}/win-build/gcc-win/bin/gcc.exe"
    CC                = f"{TOOLS_DIR}/win-build/gcc-psx/cc1psx.exe"
    CC272             = f"{TOOLS_DIR}/win-build/gcc-2.7.2-win/cc1psx.exe"
    OBJDIFF           = f"{OBJDIFF_DIR}\\objdiff.exe"
    OBJDIFF_GENSCRIPT = f"{OBJDIFF_DIR}\\objdiff_generate.py"
    POSTBUILD         = f"{PYTHON} {TOOLS_DIR}\\postbuild.py"
    DUMPSXISO         = f"{PSXISO_DIR}\\dumpsxiso.exe"
    ICONV             = f"{TOOLS_DIR}\\win-build\\iconv\\iconv.bat"

# Compilation flags (General)
INCLUDE_FLAGS   = f"-Iinclude -I {BUILD_DIR} -Iinclude/psyq -Iinclude/decomp"
OPT_FLAGS       = "-O2"
ENDIAN          = "-EL"
DL_EXE_FLAGS    = "-G8"
DL_OVL_FLAGS    = "-G0"

# Compilation flags (Tool specific)
# Note - MASPSX: Some of the files from SD library modifies the parameters, see `ninja_setup_list_add_source`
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

TARGETS_POSTBUILD = ["main", "bodyprog", "screens/b_konami", "screens/stf_roll", "screens/stream", "screens/option", "maps/map3_s06", "maps/map4_s05", "maps/map5_s01", "maps/map6_s01", "maps/map1_s04", "maps/map4_s00", "maps/map4_s06", "maps/map6_s05", "maps/map2_s03"]

ICONV_REQUIRED = []

def ninja_setup_list_add_source(target_path: str, source_path: str, ninjaFile, objdiff_file, non_matching_enabled: bool, game_version: str, is_main: bool):
    
    skipAsm       = False
    src_path      = Path(source_path)
    src_path_name = src_path.name
    
    if objdiff_file != None:
        skipAsm = True
        non_matching_enabled = True
        if sys.platform == "linux" or sys.platform == "linux2":
            source_target_path = re.sub(r"^src", fr"asm/{game_version}", source_path)
        elif sys.platform == "win32":
            source_target_path = re.sub(r"^src", fr"asm\\{game_version}", source_path)
        source_target_path = re.sub(r".c$", r".s", source_target_path)
        if sys.platform == "linux" or sys.platform == "linux2":
            expected_path = re.sub(fr"^build/{game_version}/src", fr"expected/{game_version}", target_path)
        elif sys.platform == "win32":
            expected_path = re.sub(fr"^build\\{game_version}\\src", fr"expected\\{game_version}", target_path)
        
        if os.path.exists(source_target_path):
            if is_main:
                objdiff_file.build(outputs=f"{expected_path}.o", rule="as", inputs=source_target_path,
                    variables={
                        "DLFLAG": DL_EXE_FLAGS
                    }
                )
            else:
                objdiff_file.build(outputs=f"{expected_path}.s.o", rule="as", inputs=source_target_path,
                    variables={
                        "DLFLAG": DL_OVL_FLAGS
                    }
                )
        else:
            return
    
    islibkPad = True if src_path.is_relative_to(Path("./src/bodyprog/libkpad")) else False    
    isMap     = True if src_path.is_relative_to(Path("./src/maps")) else False
    isScreen  = True if src_path.is_relative_to(Path("./src/screens")) else False
        
    
    # ////////////////////////////////
    # PRE-PROCESSOR RULES
    # ////////////////////////////////
    
    # Checks if the path indicates that the source file comes from a map file
    # in order to asign map flag
    ninjaFile.build(
        outputs=f"{target_path}.i", rule="cpp", inputs=source_path,
        variables={
            "VERSION":         f"-DVER_{game_version}",
            "MAPIDFLAG":       f"-D{(re.search(r"map\d_s\d\d", source_path)[0]).upper()}" if isMap else None,
            "SKIPASMFLAG":     "-DSKIP_ASM" if skipAsm else None,
            "NONMATCHINGFLAG": "-DNON_MATCHING" if non_matching_enabled else None
        }
    )    
    
    # ////////////////////////////////
    # COMPILER RULES
    # ////////////////////////////////
    
    # Checks:
    # Enables `SHIFT-JIS` or `ISO-8859-1` (for PAL release) conversion if any of these files is detected:
    # Assign proper DL flag for the executable or the overlays
    # Assign proper compiler version for the `libkpad` compilation
    ninjaFile.build(
        outputs=f"{target_path}.sjis.i", rule="iconv", inputs=f"{target_path}.i", implicit=f"{target_path}.i",
        variables={
            "FORMAT": "ISO-8859-1" if game_version == "EUR" else "SHIFT-JIS"
        }
    )
    ninjaFile.build(
        outputs=f"{target_path}.c.s", rule="cc" if islibkPad == False else "cc272", inputs=f"{target_path}.sjis.i", implicit=f"{target_path}.sjis.i",
        variables={
            "DLFLAG": DL_OVL_FLAGS if is_main == False and islibkPad == False else DL_EXE_FLAGS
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
            "EXPANDIVFLAG": "--expand-div" if src_path_name == "smf_mid.c" or src_path_name == "smf_io.c" else None,
            "DLFLAG":       DL_OVL_FLAGS   if is_main == False and islibkPad == False                      else DL_EXE_FLAGS,
            "MASPSXVER":    MASPSX_VER     if islibkPad == False                                          else "2.67"
        }
    )
    
    
    if objdiff_file != None:
        return f"{expected_path}.s.o"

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
        command=f"{CPP} -P -MMD -MP -MT $out -MF $out.d {CPP_FLAGS} $VERSION $MAPIDFLAG $SKIPASMFLAG $NONMATCHINGFLAG -o $out $in",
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
        command=f"{MASPSX} {MASPSX_FLAGS} --aspsx-version=$MASPSXVER $EXPANDIVFLAG {AS_FLAGS} $DLFLAG -o $out $in",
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
        "objdiff-config", description="objdiff-config",
        command=f"{PYTHON} {OBJDIFF_GENSCRIPT} --ninja $in $version",
    )

def ninja_build(split_entries, game_version: str, objdiff_mode: bool, skip_checksum: bool, non_matching: bool):
    
    elfBuildRequirements      = []
    entriesPaths              = []
    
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
    
    for split_config in split_entries:        
        for split_entry in split_config.SPLIT_ENTRIES:
            
            isMain = True if split_config.SPLIT_BASENAME == "main" else False
            
            for entry in split_entry:
                seg = entry.segment
                
                if entry.object_path is None:
                    continue
                
                if seg.type[0] == ".":
                    continue
                
                source_path = str(entry.src_paths[0])
                target_path = str(entry.object_path)
                
                match seg.type:
                    case "asm" | "data" | "sdata" | "bss" | "sbss" | "rodata" | "header" | "hasm":
                        ninjaFile.build(outputs=target_path, rule="as", inputs=source_path, variables={ "DLFLAG": DL_OVL_FLAGS if isMain == False else DL_EXE_FLAGS } )
                        
                    case "c":
                        target_path_no_ext = target_path.removesuffix(".c.o")
                        ninja_setup_list_add_source(target_path_no_ext, source_path, ninjaFile, None, non_matching, game_version, isMain)
                        
                        if objdiff_mode:
                            temp = ninja_setup_list_add_source(target_path_no_ext, source_path, ninjaNonmatchingFile, ninjaDiffFile, True, game_version, isMain)
                            if temp != None: objdiffConfigRequirements.append(temp)
                    case "bin":
                        ninjaFile.build(outputs=target_path, rule="ld", inputs=source_path)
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
                
                
                elfBuildRequirements.append(target_path)
        
        output = f"{BUILD_DIR}/{game_version}/out"
        match split_config.SPLIT_BASENAME:
            case "BODYPROG.BIN" | "B_KONAMI.BIN":
                split_config.SPLIT_BASENAME = f"1ST/{split_config.SPLIT_BASENAME}"
                output = f"{output}/{split_config.SPLIT_BASENAME}"
            case "main":
                output = f"{output}/{RELEASES[game_version]["EXE"]}"
            case _:
                split_config.SPLIT_BASENAME = f"VIN/{split_config.SPLIT_BASENAME}"
                output = f"{output}/{split_config.SPLIT_BASENAME}"
        
        ninjaFile.build(
            outputs=f"{output}.elf",
            rule="elf",
            inputs=split_config.SPLIT_LINKER,
            variables={
                "undef_sym_path": split_config.SPLIT_UNDEF_SYM,
                "undef_fun_path": split_config.SPLIT_UNDEF_FUN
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
            
            if target in split_config.SPLIT_SRC:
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
        ninjaDiffFile.build(outputs=f"{EXPECTED_DIR}/{game_version}/objdiff.ok", rule="objdiff-config", inputs=f"{OBJDIFF_DIR}/config-retail.yaml",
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
        shutil.rmtree(EXPECTED_DIR, ignore_errors=True)

def extract_files(version: str):
    print(f"Extracting files for version {version}")
    
    targetAssets = f"{ASSETS_DIR}/{version}"
    targetRom    = f"{ROM_DIR}/{version}"
    
    shutil.rmtree(targetAssets, ignore_errors=True)
    shutil.rmtree(targetRom, ignore_errors=True)
    
    dumpsxisoFlags = f"-x {ROM_DIR}/{version} -s {ROM_DIR}/{version}/layout.xml {IMAGE_DIR}/{RELEASES[version]["SER"]}.bin"

    os.system(f"{DUMPSXISO} {dumpsxisoFlags}")
    subprocess.call([PYTHON, f"{TOOLS_DIR}/silentassets/extract.py",
    "-exe", f"{targetRom}/{RELEASES[version]["EXE"]}",
    "-fs", f"{targetRom}/{GAMEFILE_SILENT}",
    "-fh", f"{targetRom}/{GAMEFILE_HILL}",
    targetAssets])

def splat_generate(yaml_path: str, generate_everything: bool):
    if generate_everything:
        subprocess.call(["splat", "split", "--disassemble-all", "--make-full-disasm-for-code", yaml_path])
    else:
        subprocess.call(["splat", "split", "--disassemble-all", yaml_path])

def main():
    parser = argparse.ArgumentParser(description="Configure the project")
    parser.add_argument(
        "-iso_e", "--iso_extract",
        help="Extract game files (Use -ver/--game_version to extract files from a specific version)",
        action="store_true"
    )
    parser.add_argument(
        "-obj", "--objdiff_config",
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
        default=0
    )
    args = parser.parse_args()

    skipChecksumOption    = args.skip_checksum or False
    objdiffConfigOption   = args.objdiff_config or False
    nonMatchingOption     = args.non_matching or False
    #shiftableEnabled      = args.shiftable or False
    threads               = args.jobs
    gameVersionSel        = None
    yamlsPaths            = []
    yamlMaps              = []
    splitsYamlInfo        = []
    
    print(threads)
    return
    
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
    
    if args.setup == None or shiftableEnabled == True:
        yamlsPaths.extend(YAML_EXECUTABLE)
        yamlsPaths.extend(YAML_ENGINE)
        yamlsPaths.extend(YAML_SCREENS)
        yamlMaps.extend(YAML_MAPS_0)
        yamlMaps.extend(YAML_MAPS_1)
        yamlMaps.extend(YAML_MAPS_2)
        yamlMaps.extend(YAML_MAPS_3)
        yamlMaps.extend(YAML_MAPS_4)
        yamlMaps.extend(YAML_MAPS_5)
        yamlMaps.extend(YAML_MAPS_6)
        yamlMaps.extend(YAML_MAPS_7)
        if gameVersionSel == "EUR":
            yamlsPaths.extend(YAML_ITEMS)
            for yamlMap in yamlMaps:
                for x in range(1,4):
                    yamlsPaths.extend([f"{yamlMap[:-7]}{x}{yamlMap[-6:]}"])
        else:
            yamlsPaths.extend(yamlMaps)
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
                case "cre":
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
                case "map":
                    yamlMaps.extend(YAML_MAPS_0)
                    yamlMaps.extend(YAML_MAPS_1)
                    yamlMaps.extend(YAML_MAPS_2)
                    yamlMaps.extend(YAML_MAPS_3)
                    yamlMaps.extend(YAML_MAPS_4)
                    yamlMaps.extend(YAML_MAPS_5)
                    yamlMaps.extend(YAML_MAPS_6)
                    yamlMaps.extend(YAML_MAPS_7)
                    if gameVersionSel == "EUR":
                        for yamlMap in yamlMaps:
                            for x in range(1,4):
                                yamlsPaths.extend([f"{yamlMap[:-7]}{x}{yamlMap[-6:]}"])
                    else:
                        yamlsPaths.extend(yamlMaps)
                case _:
                    try:
                        if re.match(r"m\d\d", lowerBinName):
                            yamlsPaths.extend([globals()[f"YAML_MAPS_{int(lowerBinName[1])}"][int(lowerBinName[2])]])
                        elif re.match(r"m\dx", lowerBinName):
                            yamlsPaths.extend(globals()[f"YAML_MAPS_{int(lowerBinName[1])}"])
                        else:
                            print("No recognizable overlay has been assigned.")
                            sys.exit(1)
                    except:
                        print("Overlay(s) not found.")
                        sys.exit(1)
    
    print("Cleaning compilation files")
    clean_working_files(False, objdiffConfigOption)
    
    # Generates splits.
    jobs = []
    for yamlInfo in yamlsPaths:
        path = f"{CONFIG_DIR}/{gameVersionSel}/{yamlInfo}"
        splitInfo = split_info.load([Path(path)])
        jobs.append(threading.Thread(target=splat_generate, args=(path, objdiffConfigOption)).start())
        
    
    # Gets splits data.
    for yamlInfo in yamlsPaths:
        path = f"{CONFIG_DIR}/{gameVersionSel}/{yamlInfo}"
        splitInfo = split_info.load([Path(path)])
        
        splitsEntries = []
        for segments in split.initialize_segments(splitInfo["segments"]):
            splitsEntries.extend(segments.get_linker_entries())
        
        splitsYamlInfo.append(YAML_INFO([splitsEntries],
        splitInfo["options"]["basename"],
        splitInfo["options"]["src_path"],
        splitInfo["options"]["ld_script_path"],
        splitInfo["options"]["undefined_funcs_auto_path"],
        splitInfo["options"]["undefined_syms_auto_path"]))
    
    ninja_build(splitsYamlInfo, gameVersionSel, objdiffConfigOption, skipChecksumOption, nonMatchingOption)
    
    if objdiffConfigOption:
        subprocess.call([PYTHON, "-m", "ninja", "-f", "objdiff.ninja"])
        

if __name__ == "__main__":
    main()
