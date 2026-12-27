-- 底栏 5 项与自定义快捷动作片段（SimpleUI 3.2.0）
-- 直接套用请运行 scripts/apply_ui.py；这里只作参考。
-- 长按底栏可进入 SimpleUI 设置；自定义图标放在
-- /mnt/us/koreader/settings/simpleui/sui_icons/

    ["simpleui_bar_tabs"] = {
        [1] = "home",           -- 书库
        [2] = "homescreen",     -- 首页
        [3] = "history",        -- 历史
        [4] = "custom_qa_2",    -- 微信读书
        [5] = "custom_qa_3",    -- Z-library
    },
    ["simpleui_loaded_version"] = "3.2.0",
    ["simpleui_qa_custom_qa_2"] = {
        ["dispatcher_action"] = "weread_bookshelf",
        ["icon"] = "/mnt/us/koreader/settings/simpleui/sui_icons/weread.png",
        ["label"] = "微信读书",
    },
    ["simpleui_qa_custom_qa_3"] = {
        ["dispatcher_action"] = "zlibrary_search",
        ["icon"] = "/mnt/us/koreader/settings/simpleui/sui_icons/zlibrary.png",
        ["label"] = "Z-library",
    },
    ["simpleui_qa_list"] = {
        [1] = "custom_qa_2",
        [2] = "custom_qa_3",
    },
