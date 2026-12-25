#include "main/file_info.h"

/** Convenience macros to convert constant filenames to `name0123` and `name4567`. */
#define FA2N(c) (((u8)(c) - 0x20) & 0x3f)
#define FNP(c0, c1, c2, c3) (FA2N(c0) | (FA2N(c1) << 6) | (FA2N(c2) << 12) | (FA2N(c3) << 18))
#define FN(c0, c1, c2, c3, c4, c5, c6, c7) FNP(c0, c1, c2, c3), FNP(c4, c5, c6, c7)

s_FileInfo g_FileTable[FS_FILE_COUNT] = {
#if VERSION_IS(USA)
    #include "main/file_table.USA.inc"
#elif VERSION_IS(JAP0)
    #include "main/file_table.JAP0.inc"
#elif VERSION_IS(JAP1) || VERSION_IS(JAP2)
    #include "main/file_table.JAP1.inc"
#elif VERSION_IS(EUR)
    #include "main/file_table.EUR.inc"
#endif
};

char* g_FilePaths[] = {
    "\\1ST\\",
    "\\ANIM\\",
    "\\BG\\",
    "\\CHARA\\",
    "\\ITEM\\",
    "\\MISC\\",
    "\\SND\\",
    "\\TEST\\",
    "\\TIM\\",
    "\\VIN\\",
#if VERSION_REGION_IS(PAL)
    "\\VIN2\\",
    "\\VIN3\\",
    "\\VIN4\\",
    "\\VIN5\\",
#endif
    "\\XA\\"
};

char* g_FileExts[] = {
    ".TIM",
    ".VAB",
    ".BIN",
    ".DMS",
    ".ANM",
    ".PLM",
    ".IPD",
    ".ILM",
    ".TMD",
    ".DAT",
    ".KDT",
    ".CMP",
#if VERSION_REGION_IS(PAL)
    ".TXT"
#endif
};

u32 g_FileXaLoc[] = {
#if VERSION_IS(USA)
    0x00000,
    0x099BF,
    0x0A227,
    0x0B377,
    0x0D0BF,
    0x0EA57,
    0x0F997,
    0x1096F,
    0x16F07,
    0x19797,
    0x00000
#elif VERSION_IS(JAP0)
    0x00000,
    0x099C3,
    0x0A22B,
    0x0B37B,
    0x0D0C3,
    0x0EA5B,
    0x0F99B,
    0x10973,
    0x16F0B,
    0x1979B,
    0x00000
#elif VERSION_IS(JAP1) || VERSION_IS(JAP2)
    0x00000,
    0x099C4,
    0x0A22C,
    0x0B37C,
    0x0D0C4,
    0x0EA5C,
    0x0F99C,
    0x10974,
    0x16F0C,
    0x1979C,
    0x00000
#elif VERSION_IS(EUR)
    0x00000,
    0x0B847,
    0x0C0AF,
    0x0D1FF,
    0x0EF47,
    0x108DF,
    0x1181F,
    0x127F7,
    0x18D8F,
    0x1B61F,
    0x00000
#endif
};
