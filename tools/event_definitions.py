"""
AIO 埋点事件字典。
来源：https://pf6xrzskv9.feishu.cn/wiki/LCqNw3gx9iG7pMkolgycQIvPnie
已读取全部 32 个 Sheet（Flashcard V1 ～ Jan Sprint3），共收录 355 个 Web 端事件。
"""

# event_name → 人类可读描述（中文）
AIO_EVENT_DEFINITIONS: dict[str, str] = {

    # ── AI Tutor / AI Chat ────────────────────────────────────────────────────
    "Web_FC_AITutor_onboardingCard_show":   "弹出 AI Tutor 引导卡片",
    "Web_FC_AITutor_Enter":                 "进入 AI Tutor 语音模式",
    "Web_FC_AITutor_Duration":              "AI Tutor 语音 session 时长记录",
    "Web_FC_AITutor_End":                   "AI Tutor 点击 End",
    "Web_FC_AITutor_Mute":                  "AI Tutor 点击静音",
    "Web_FC_AITutor_Warn_Limit":            "AI Tutor 达到每日限额警告",
    "Web_FC_AITutor_Warn_Microphone":       "AI Tutor 麦克风权限警告",
    "Web_FC_AITutor_Permission_Microphone": "AI Tutor 系统麦克风权限弹窗",
    "Web_FC_AITutor_Warn_MicrophoneDenied": "AI Tutor 麦克风权限被拒绝",
    "Web_FC_AITutor_Warn_Silence":          "AI Tutor 长时间静默警告",
    "Web_FC_AITutor_Silence_Resume":        "AI Tutor 静默后选择 Resume",
    "Web_FC_AITutor_Silence_End":           "AI Tutor 静默后选择 End",
    "Web_FC_AITutor_Warn_Network":          "AI Tutor 网络问题警告",
    "Web_FC_AITutor_Network_Reconnect":     "AI Tutor 网络警告 → Reconnect",
    "Web_FC_AITutor_Network_End":           "AI Tutor 网络警告 → End",
    "Web_FC_AITutor_SystemError_Retry":     "AI Tutor 系统错误 → Retry",
    "Web_FC_AITutor_SystemError_End":       "AI Tutor 系统错误 → End",
    "ai_tutor_stream_abnormal_end":         "AI Tutor 流式输出异常中断",

    # ── Mastery / Learning Path ───────────────────────────────────────────────
    "FC_Web_set_loading_view":              "进入 Home Loading 动画页",
    "FC_Web_set_loading_suc":               "Learning Path 加载完成",
    "FC_Web_set_loading_fail":              "Learning Path 加载失败",
    "FC_Web_set_loading_retry":             "Learning Path 加载失败后 Retry",
    "FC_Web_set_mastery_view":              "展示 Mastery Learning Path",
    "FC_Web_set_onboarding_view":           "展示 0 进度页（Learning path is ready）",
    "FC_Web_set_mastered_all_view":         "展示 100% 全掌握页面",
    "FC_Web_set_quick_entry_click":         "点击 Learning/Quiz/Podcast/AI Tutor 快捷入口",
    "FC_Web_path_node_click":               "点击 Topic 或 Section 节点",
    "FC_Web_path_mode_click":               "选择学习模式（Learning/Flashcard/Quiz）",
    "FC_Web_path_mark_as_mastered_click":   "点击 Mark as Mastered",
    "FC_Web_path_view_switch":              "切换 Path/Map 视图",
    "FC_Web_topic_star_update":             "Topic 星级更新",
    "FC_Web_mastery_percent_update":        "总掌握度百分比更新",
    "FC_Web_learning_session_finish":       "完成一个学习单元",
    "FC_Web_set_update_mastery":            "点击更新 Mastery",

    # ── Walk Me Through SG（Live Session）────────────────────────────────────
    "FC_Web_sg_aitutor_card_view":          "弹出 Walk Me Through 卡片",
    "FC_Web_sg_aitutor_card_click":         "点击 Walk Me Through",
    "FC_Web_sg_aitutor_header_click":       "点击 SG Header 上的 AI Tutor",
    "FC_Web_livesession_enter":             "进入 Live Session",
    "FC_Web_livesession_play_pause":        "Live Session 播放/暂停",
    "FC_Web_livesession_topic_switch":      "Live Session 手动切换 Topic",
    "FC_Web_livesession_script_toggle":     "Live Session 展开/收起脚本",
    "FC_Web_livesession_clips_toggle":      "Live Session 展开/收起 Clips",
    "FC_Web_livesession_raisehand_click":   "Live Session 点击 Raise Hand",
    "FC_Web_livesession_resume":            "Live Session 点击 Resume",
    "FC_Web_livesession_topic_complete":    "Live Session 单个 Topic 播完",
    "FC_Web_livesession_close":             "关闭 Live Session",
    "FC_Web_livesession_finish_page_view":  "Live Session 完成页展示",
    "FC_Web_livesession_finish_action":     "Live Session 完成页点击 CTA",

    # ── Podcast（Web）────────────────────────────────────────────────────────
    "Web_FC_Podcast_Tab_Click":             "点击 Podcast Tab",
    "Web_FC_Podcast_Create_Click":          "点击 Create New Podcast",
    "Web_FC_Podcast_List_Item_Click":       "从列表点击进入 Podcast",
    "Web_FC_Podcast_Delete":                "删除 Podcast",
    "Web_FC_Podcast_Speaker_Preview":       "试听 Speaker 声音",
    "Web_FC_Podcast_Generate":              "提交 Podcast 生成请求",
    "Web_FC_Podcast_Generate_Result":       "Podcast 生成结果回调",
    "Web_FC_Podcast_Play_Show":             "Podcast 播放页曝光",
    "Web_FC_Podcast_Control":               "Podcast 播放控制（暂停/快退/快进）",
    "Web_FC_Podcast_Speed_Change":          "Podcast 调整倍速",
    "Web_FC_Podcast_Transcript_Click":      "Podcast 点击 Transcript 跳转",
    "Web_FC_Podcast_RaiseHand_Click":       "Podcast 点击 Raise Hand",
    "Web_FC_Podcast_RaiseHand_Quit":        "Podcast 退出 Raise Hand",
    "Web_FC_Podcast_Complete":              "Podcast 完整播完",
    "Web_FC_Podcast_Quit":                  "退出 Podcast 播放页",
    "Web_FC_Podcast_Pop_show":              "Podcast Popup 展示",
    "Web_FC_Podcast_Pop_Close":             "Podcast Popup 关闭",
    "Web_FC_Podcast_MiniPlayer_Show":       "Podcast 迷你播放器出现",
    "Web_FC_Podcast_MiniPlayer_Expand":     "Podcast 迷你播放器展开",
    "Web_FC_Podcast_MiniPlayer_Close":      "Podcast 迷你播放器关闭",
    "Web_FC_Podcast_MiniPlayer_Operate":    "Podcast 迷你播放器操作",

    # ── AIO 首页 & 导航 ────────────────────────────────────────────────────────
    "Web_Home":                             "Web Solver 主站曝光",
    "Web_V_quiz-home":                      "AIO 首页曝光",
    "FC_Web_AIO_Home_View":                 "AIO AI Study 首页曝光",
    "FC_Web_AIO_Home_Banner_Create":        "AIO 首页 Banner 点击创建 Set",
    "FC_Web_AIO_Home_Banner_Continue":      "AIO 首页 Banner 点击 Continue Learning",
    "FC_Web_AIO_QuickTool_Click":           "AIO 首页点击功能入口（Flashcard/Quiz/Podcast 等）",
    "FC_Web_AIO_QuickTool_Show":            "AIO 功能入口弹窗曝光",
    "FC_Web_AIO_QuickTool_Create":          "Quicktools 中创建新 Set",
    "FC_Web_AIO_QuickTool_Set_Click":       "Quicktools 中点击某个 Set",
    "FC_Web_AIO_QuickTool_Create_EP":       "Quicktools 中创建新 Exam",
    "FC_Web_AIO_QuickTool_Exam_Click":      "Quicktools 中点击某个 Exam",
    "FC_Web_AIO_Viewall_Click":             "AIO 首页点击 View All",
    "FC_Web_AIO_BackHome_Click":            "AIO 首页点击 Back to Home",
    "Web_FC_Section_Impression":            "Study 模块曝光",
    "Web_FC_Section_Affix_Change":          "用户下滑吸顶完成",
    "Flashcard_Web_Dashboard_Enter":        "点击 AI Study 侧边栏进入",

    # ── Landing Page ──────────────────────────────────────────────────────────
    "Web_AIO_LP_AIstudy":                   "进入 AIO AI Study Landing Page",
    "Web_Landing_CTA_Cliked":               "Landing Page 点击 CTA 按钮",
    "Web_EP_LP_Show":                       "EP Landing Page 展示",
    "Web_EP_LP_PredictNow":                 "EP Landing Page 点击 Predict Now",
    "Web_EP_LP_Predict":                    "EP Landing Page 点击 Predict 按钮",
    "Web_EP_LP_User_Signup_Show":           "EP Landing Page 注册窗口曝光",
    "Web_EP_LP_User_Login_Click":           "EP Landing Page 点击 Login",

    # ── 注册 / 登录 ────────────────────────────────────────────────────────────
    "Web_User_Signup_Success":              "用户注册成功",
    "Web_User_Login_Success":               "用户登录成功",
    "Web_EP_LP_User_Signup_Success":        "EP LP 注册成功",
    "Web_EP_LP_User_Login_Success":         "EP LP 登录成功",

    # ── Onboarding ────────────────────────────────────────────────────────────
    "FC_Web_Onboarding_Space":              "新用户 Onboarding 第一页展示",
    "FC_Web_Onboarding_Space_Continue":     "Onboarding 第一页点击 Continue",
    "Web_Newuser_Onboarding_Grade_Show":    "Onboarding 学段选择页展示",
    "Web_Newuser_Onboarding_Grade_Click":   "Onboarding 学段选择",
    "Web_Newuser_Onboarding_Channel_show":  "Onboarding 来源渠道展示",
    "Web_Newuser_Onboarding_Channel_Click": "Onboarding 来源渠道选择",
    "FC_Web_Onb_Learning_Goals_Show":       "Onboarding 学习目的页展示",
    "FC_Web_Onb_Learning_Goals_Continue":   "Onboarding 学习目的页 Continue",
    "FC_Web_Onb_Value_Show":                "Onboarding 价值页展示",
    "FC_Web_Onb_Value_Continue":            "Onboarding 价值页 Continue",
    "FC_Web_Onb_Txt_Upload_Click":          "Onboarding Text 上传点击",
    "FC_Web_Onb_Youtube_Upload_Click":      "Onboarding YouTube 上传点击",
    "FC_Web_Onb_Sample_Subject_Click":      "Onboarding 选择 Sample 科目",
    "FC_Web_Onb_Set_Loading":               "Onboarding Loading 页展示",
    "FC_Web_Onb_Set_Loading_Skip":          "Onboarding Loading 页跳过",
    "FC_Web_Onb_Set_Path_Show":             "Onboarding Learning Path 展示",
    "FC_Web_Onb_Set_Path_Start":            "Onboarding 点击 Start Studying",
    "FC_Web_Onb_Set_Tooltip_Close":         "Onboarding 详情页 Tooltip 关闭",
    "FC_Web_College":                       "Onboarding 选择大学/研究生学段",
    "Flashcard_Web_onboarding_show":        "Onboarding 引导弹窗展示",
    "Flashcard_Web_onboarding_start":       "Onboarding 点击 Get Started",
    "Flashcard_Web_OB_trysample":           "Onboarding 点击 Try Sample",
    "Flashcard_Web_OB_Gensample":           "Onboarding 点击 Generate Sample",
    "FC_Web_OB_show":                       "Onboarding 引导上传弹窗展示",
    "FC_Web_OB_generate":                   "Onboarding 点击 Generate Materials",
    "FC_Web_OB_Loading_View":               "Onboarding Loading 页展示（实验组）",
    "FC_Web_OB_SuccessAnim":                "Onboarding 成功动效",
    "FC_Web_Sample_Deck_View":              "Onboarding 进入 Sample Deck 详情页",

    # ── 上传 / 创建 Set ────────────────────────────────────────────────────────
    "FC_Web_Create_Button_Click":           "点击 Create/上传 按钮",
    "Flashcard_Web_Upload":                 "用户点击上传按钮",
    "Flashcard_Web_Upload_Type":            "用户成功上传文件（记录文件类型）",
    "Flashcard_Web_Upload_Picker":          "吊起文件选择器",
    "Web_FC_Upload_Uploader_Google":        "点击 Google Drive 上传",
    "Flashcard_Web_Select_Pages_Click":     "点击 Select Page（PDF 选页）",
    "FC_Web_PDFPage_Confirm":               "PDF 选页后点击 Confirm",
    "FC_Web_PDFPage_Cancel":                "PDF 选页后点击 Cancel",
    "FC_Web_File_Add":                      "其他类型文件点击 Add",
    "FC_Web_Deck_Generate":                 "点击 Generate 生成 Set",
    "FC_Web_Upload_Win_Close":              "关闭上传弹窗",
    "FC_Web_FileTitle_gen_Succes":          "文件上传命名成功",
    "Flashcard_Web_Title_success":          "Deck 名称命名成功",
    "Flashcard_Web_Creation_Success":       "Set 创建成功",
    "Flashcard_Web_Upload_NameSet_Impression": "Deck 命名弹窗展示",
    "FC_Web_Add_Source":                    "点击 Add Source",
    "FC_Web_OB_trysample_Back":             "Try Sample 弹窗点击返回",

    # ── Deck 详情页 ────────────────────────────────────────────────────────────
    "Web_FC_DeckPage_Impression":           "Deck 详情页曝光",
    "FC_Web_Source_Tab":                    "展开/收起 Source Panel",
    "FC_Web_AugS2_Source_Scroll":           "滑动 Source Panel",
    "FC_Web_AugS2_Source_Resize":           "拖拽调整 Source Panel 宽度",
    "Web_AugS2_Chat_Toggle":                "展开/收起 AI Chatbot Panel",
    "Web_AugS2_Chat_User_Send":             "在 Chatbot 中发送消息",
    "Flashcard_Web_Share_DeckClick":        "点击 Share Deck",
    "Web_FC_RenameSource":                  "重命名 Source 文件名",
    "Web_FC_YouTubePlayer_Appear":          "YouTube 播放器出现",
    "Web_FC_YouTubePlayer_TimeStamp_Success": "YouTube Reference 时间戳跳转成功",
    "Web_FC_YouTubePlayer_Transcript_Success": "YouTube Reference Transcript 跳转成功",

    # ── 学习功能（Flashcard / Learn / Quiz）──────────────────────────────────
    "Flashcard_Web_Study":                  "点击 Study（进入学习）",
    "Flashcard_Web_DeckClick":              "点击进入某个 Deck",
    "Flashcard_Web_Learn_entry":            "真正进入学习功能",
    "Flashcard_Web_StudyGuide_Enter":       "进入 StudyGuide Tab",
    "Flashcard_Web_Flashcard":              "进入 Flashcard Tab",
    "Flashcard_Web_Quizzes":                "进入 Quiz Tab",
    "FC_Web_Tab_Arrow":                     "点击 Tab 导航箭头",
    "FC_Web_Crd_Lrn_Md":                    "进入 Flashcard 模式",
    "FC_Web_Crd_Lrn_Exit_Quit":             "退出 Flashcard 模式",
    "FC_Web_Crd_Lrn_Fin":                   "完成 Flashcard 模式",
    "FC_Web_ShuffleCrd_Off":                "关闭 Flashcard Shuffle",
    "FC_Web_ShuffleCrd_On":                 "打开 Flashcard Shuffle",
    "Flashcard_Web_Learn_Start":            "开始 Learn 模式",
    "Flashcard_Web_Learn_Exit_Quit":        "退出 Learn 模式",
    "Flashcard_Web_Learn_Finish":           "完成 Learn 模式",
    "Flashcard_Web_Quiz_Level":             "选择 Quiz 难度",
    "Flashcard_Web_Quiz_Qnumber":           "选择 Quiz 题目数量",
    "Flashcard_Web_Practice_Finish":        "完成 Quiz",
    "Flashcard_Web_Practice_Exit":          "退出 Quiz 模式",
    "FC_Web_Quiz_SoundOff":                 "Quiz 静音",
    "FC_Web_Quiz_SoundOn":                  "Quiz 开启声音",

    # ── Study Guide (SG) ──────────────────────────────────────────────────────
    "Flashcard_Web_SG_Summary":             "Study Guide 切换到 Summary",
    "Flashcard_Web_Summary_Scroll":         "Study Guide Summary 下滑",
    "Flashcard_Web_SG_Fullnotes":           "Study Guide 切换到 Full Notes",
    "Flashcard_Web_SG_Toolbar":             "Study Guide 功能条展示",
    "Flashcard_Web_SG_Toolbar_Morede":      "Study Guide 功能条 More Details",
    "Flashcard_Web_SG_Toolbar_Simpl":       "Study Guide 功能条 Simplify",
    "Flashcard_Web_SG_Toolbar_Ask":         "Study Guide 功能条 Ask Solvi",
    "Flashcard_Web_SG_Toolbar_Ref":         "Study Guide 功能条 Reference",
    "Flashcard_Web_SG_Card_Pin":            "Study Guide 卡片 Pin",
    "Flashcard_Web_SG_Card_Delete":         "Study Guide 卡片删除",
    "Flashcard_Web_SG_Pin_Click":           "Study Guide 侧边栏 Pin 图标点击",
    "FC_Web_SG_Pic_Click":                  "Study Guide 图片点击",
    "FC_Web_SG_Pic_Close":                  "Study Guide 图片关闭",
    "FC_Web_SG_download_click":             "Study Guide 点击 Download",
    "FC_Web_SG_download_initiated":         "Study Guide 下载界面打开",
    "FC_Web_SG_download_success":           "Study Guide 下载成功",

    # ── Mindmap ────────────────────────────────────────────────────────────────
    "FC_Web_MM_Tab":                        "进入 Mindmap Tab",
    "FC_Web_MM_Click":                      "点击切换到 Mindmap",
    "FC_Web_MM_Loading_View":               "Mindmap Loading 状态",
    "FC_Web_MM_Loading_Fail":               "Mindmap 生成失败",
    "FC_Web_MM_Retry":                      "Mindmap 点击重新生成",
    "FC_Web_MM_Gen":                        "点击生成 Mindmap",
    "FC_Web_MM_Gen_Success":                "Mindmap 生成成功",
    "FC_Web_MM_New_Gen":                    "Add Source 后重新生成 Mindmap",
    "FC_Web_MM_Empty_View":                 "无 Mindmap 页面展示",
    "FC_Web_MM_Expand":                     "Mindmap 放大",
    "FC_Web_MM_Download":                   "Mindmap 下载",
    "FC_Web_MM_Ratio_Click":                "Mindmap 选择比例",
    "FC_Web_MM_Drag":                       "Mindmap 拖拽画布",
    "FC_Web_MM_KP_Click":                   "Mindmap 点击具体知识点",

    # ── Reference ─────────────────────────────────────────────────────────────
    "FC_Web_Reference_Gen_Succ":            "成功生成 Reference",
    "FC_Web_Reference_Appear_Succ":         "成功展示 Reference",
    "FC_Web_Reference_Click":               "用户点击 Reference 卡片",
    "FC_Web_Reference_Dropdown_Appear":     "Reference 多来源下拉菜单出现",
    "FC_Web_Reference_Generate_Fail":       "Reference 生成失败",
    "FC_Web_Reference_Highlight_Success":   "Reference 高亮内容成功",
    "FC_Web_Reference_Highlight_Failure":   "Reference 高亮内容失败",
    "FC_Web_Reference_Source_Failure":      "Reference Source 渲染失败",
    "FC_Web_Reference_Source_Retry_Click":  "Reference Source Retry 点击",
    "FC_Web_Reference_Source_Retry_Succ":   "Reference Source Retry 成功",

    # ── Exam Predictor (EP) ───────────────────────────────────────────────────
    "Web_EP_Tab":                           "点击 Exam Predictor Tab",
    "Web_V_exam-home":                      "进入 Exam Predictor 页面",
    "Web_EP_Page_View":                     "EP 页面曝光",
    "Web_EP_OB_View":                       "EP Onboarding 弹窗曝光",
    "Web_EP_OB_Start":                      "EP Onboarding 开始",
    "Web_EP_OB_Sample":                     "EP 空页面点击 Sample",
    "Web_EP_Create_Exam":                   "EP 创建 Exam",
    "Web_EP_Choose_File":                   "EP 点击选择上传文件",
    "Web_EP_Predict_Click":                 "EP 点击 Predict 按钮",
    "Web_EP_Predict_Loading_View":          "EP Predict Loading 页展示",
    "Web_EP_Predict_Success":               "EP Predict 成功",
    "Web_EP_Predict_Fail":                  "EP Predict 失败",
    "Web_EP_KnowPoint_Click":               "EP 点击学习知识点",
    "Web_EP_Exam_Click":                    "EP 点击已创建的 Exam",
    "Web_EP_Indeck_Regen":                  "EP 重新生成 Exam",
    "Web_EP_Exam_AllowShare":               "EP Exam 允许分享",
    "Web_EP_Exam_CopyLink":                 "EP Exam 复制分享链接",
    "Web_EP_Delete":                        "EP 确认删除 Exam",
    "Web_EP_Quiz_Exit":                     "EP Quiz 界面退出",
    "Web_EP_Quiz_Result_View":              "EP Quiz 结果页展示",
    "Web_EP_Quiz_View_Exam":                "EP Quiz 结果页点击 View Exam",
    "Web_EP_KP_Progress":                   "EP 完成所有 KP Quiz",
    "EP_Prediction_Result_Impression":      "EP Prediction 结果页曝光",
    "EP_Prediction_Createmyprediction":     "EP 结果页点击 Create My Prediction",
    "FC_Web_EP_Exam_Take":                  "EP 点击 Take Exam 进入模考",
    "FC_Web_EP_Exam_question_answer":       "EP 模考作答题目",
    "FC_Web_EP_Exam_show_answer_click":     "EP 模考点击 Show Answer",
    "FC_Web_EP_Exam_submit_single_click":   "EP 模考提交单题答案",
    "FC_Web_EP_Exam_Submit":                "EP 模考点击交卷",
    "FC_Web_EP_Exam_Grade_Impression":      "EP 模考批改结果页展示",
    "FC_Web_EP_Exam_tab_click":             "EP 模考结果 Tab 点击",
    "FC_Web_EP_Exam_overview_show":         "EP 模考 AI 总结评价展示",
    "Web_EP_Cover_Popup":                   "EP Cover Paywall 弹窗展示",
    "Web_EP_Cover_Click":                   "EP Cover Paywall 点击转化按钮",
    "Web_EP_mock_first_show":               "EP 首屏 Mock 展示",
    "Web_EP_mock_first_close":              "EP 首屏 Mock 退出",
    "Web_EP_mock_first_analysis":           "EP 首屏点击 Exam Analysis",
    "FC_Web_Purchase_Popup_EP":             "EP Mock 触发 Paywall",

    # ── Cheat Sheet ───────────────────────────────────────────────────────────
    "FC_Web_EP_CS_Entry_Click":             "点击进入 Cheat Sheet 详情页",
    "FC_Web_EP_CS_Loading_Impression":      "Cheat Sheet Loading 页曝光",
    "FC_Web_EP_CS_Impression":              "Cheat Sheet 详情页曝光",
    "FC_Web_EP_CS_Back":                    "退出 Cheat Sheet 详情页",
    "FC_Web_EP_CS_Loading_Back":            "退出 Cheat Sheet Loading 页",
    "FC_Web_EP_CS_Fail_Impression":         "Cheat Sheet 生成失败弹窗",
    "FC_Web_EP_CS_Retry_Click":             "Cheat Sheet 失败后 Retry",
    "FC_Web_EP_CS_ModeSwitch_Click":        "Cheat Sheet Edit/Preview 切换",
    "FC_Web_EP_CS_LeftPanelToggle_Click":   "Cheat Sheet 左侧面板折叠/展开",
    "FC_Web_EP_CS_NewCard_Click":           "Cheat Sheet 新增卡片",
    "FC_Web_EP_CS_CardPreview_Click":       "Cheat Sheet 点击预览卡片",
    "FC_Web_EP_CS_Card_Delete":             "Cheat Sheet 删除卡片",
    "FC_Web_EP_CS_Card_Delete_Confirm":     "Cheat Sheet 确认删除卡片",
    "FC_Web_EP_CS_Card_Star":               "Cheat Sheet 收藏/取消收藏卡片",
    "FC_Web_EP_CS_Card_Formula":            "Cheat Sheet 点击公式编辑",
    "FC_Web_EP_CS_Card_Formula_Insert":     "Cheat Sheet 成功插入公式",
    "FC_Web_EP_CS_Exceed_Show":             "Cheat Sheet 内容超出显示",
    "FC_Web_EP_CS_Card_Drag":               "Cheat Sheet 拖拽调整卡片顺序",
    "FC_Web_EP_CS_Color":                   "Cheat Sheet 调整彩色/黑白",
    "FC_Web_EP_CS_Autofit":                 "Cheat Sheet 点击 Autofit",
    "FC_Web_EP_CS_Export_Click":            "Cheat Sheet 导出 PDF 或打印",
    "CheatSheet_Web_Export_Click":          "Cheat Sheet 导出 PDF 或打印",

    # ── AI Note（Web）────────────────────────────────────────────────────────
    "Web_V_ai-note":                        "进入 AI Note",
    "Web_Note_show":                        "AI Note 页面展示",
    "Web_Note_tab":                         "点击侧边栏 AI Note Tab",
    "Web_Note_Onboarding":                  "AI Note Onboarding 页展示",
    "Web_Note_Onboarding_start":            "AI Note Onboarding 点击开始录音",
    "Web_Note_create_success":              "AI Note 创建成功",
    "Web_Note_start":                       "AI Note 点击开始录音",
    "Web_Note_stop":                        "AI Note 点击停止录音",
    "Web_Note_auto_on":                     "AI Note 开启 Auto Take Notes",
    "Web_Note_auto_off":                    "AI Note 关闭 Auto Take Notes",
    "Web_Note_transcript_generate":         "AI Note 点击 Generate（生成 note）",
    "Web_Note_generate_click":              "AI Note 点击 Generate AI Note",
    "Web_Note_generate_success":            "AI Note 生成成功",
    "Web_Note_generate_insert":             "AI Note 点击 Insert AI Note",
    "Web_Note_regenerate":                  "AI Note 点击 Regenerate",
    "Web_Note_use_success":                 "AI Note 使用成功（有 Transcript）",
    "Web_Note_export_click":                "AI Note 点击导出",
    "Web_Note_export_word":                 "AI Note 导出 Word",
    "Web_Note_export_latex":                "AI Note 导出 LaTeX",
    "Web_Note_export_copy":                 "AI Note 导出复制",
    "Web_Note_export_success":              "AI Note 导出成功",
    "Web_Note_type":                        "AI Note 编辑区输入文字",
    "Web_Note_toolbar_used":                "AI Note 编辑 Toolbar 使用",
    "Web_Note_ask_success":                 "AI Note Ask Solvi 发送问题成功",
    "Web_Note_history_click":               "AI Note Dashboard 点击历史 Note",
    "Web_Note_create_new":                  "AI Note 创建新 Note",
    "Web_Note_Pic_Preview":                 "AI Note 放大图片预览",
    "Web_Note_Dashboard_start":             "AI Note Dashboard 点击开始录音",
    "Web_Note_transcript_scroll":           "AI Note 滚动 Transcript",

    # ── 商业化 ────────────────────────────────────────────────────────────────
    "FC_Web_Purchase_Popup":                "付费弹窗展示",
    "Flashcard_Web_Monetization_Pop_Click": "付费弹窗点击订阅",
    "Web_Stripe_Checkout":                  "进入 Stripe 结账页",
    "Web_In_App_Purchase":                  "内购成功",
    "Web_Checkout_Complete":                "结账完成（首次付费）",
    "FC_Web_Purchase_Suc_View":             "付费成功页展示",
    "FC_Web_Upgrade_Click":                 "点击 Upgrade 按钮",
    "FC_Web_Cover_Popup":                   "StudySet 蒙层显示",
    "FC_Web_Cover_Unlock_Click":            "StudySet 蒙层点击 Unlock for $1.99",
    "FC_Web_Cover_SeeAll_Click":            "StudySet 蒙层点击 See all plans",
    "FC_Web_Main_Cover_Set_Click":          "主页被蒙层 StudySet 点击",
    "Web_EP_Cover_Popup":                   "EP Cover Paywall 弹窗展示",
    "Web_EP_Cover_Click":                   "EP Cover Paywall 点击转化",

    # ── Share 功能 ────────────────────────────────────────────────────────────
    "Flashcard_Web_Share_DeckCopyLink":     "Deck 分享弹窗复制链接",
    "Flashcard_Web_Share_SeeDeck":          "Share 接收端点击 See Deck",
    "Flashcard_Web_Share_DeckStudythis":    "Share 接收端点击 Study This Set",
    "Flashcard_Web_Share_Save":             "Share 接收端保存为自己的 Deck",
    "FC_Web_Share_Invite":                  "Share 弹窗邀请 Email",
    "FC_Web_Share_Suc_Toast":               "Share 邀请成功 Toast 展示",
    "FC_Web_Share_Access_Change":           "Share 权限更换",

    # ── Multi-Source & Deck 内 Source 管理 ───────────────────────────────────
    "FC_Web_Add_Source_Succ":               "添加新 Source 成功",
    "FC_Web_Source_Remove_Confirm":         "确认删除 Source 弹窗",
    "FC_Web_StudyGuide_Gen_Click":          "点击生成 Study Guide（提示弹窗）",
    "FC_Web_AugS2_Source_Toggle":           "Source Panel 展开/收起",
    "FC_Web_AugS2_Source_SessionStart":     "Source Panel 开始浏览 Session",

    # ── Deck 详情页 Card 操作 ─────────────────────────────────────────────────
    "FC_Web_Crd_Dsh_Flip":                  "Deck 详情页翻转 Flashcard",
    "FC_Web_Crd_Dsh_Lrn":                   "Deck 详情页 Card 进入全屏模式",
    "FC_Web_Crd_Dsh_Nxt":                   "Deck 详情页左右翻看 Card",
    "FC_Web_Crd_Dsh_Study_SessionStart":    "Deck 详情页 Card 学习 Session 开始",
    "FC_Web_Mastery_Hover":                 "Hover 右上角 Mastery Ring",
    "Flashcard_Web_Study_Continue":         "选择 Deck 后点击 Continue 学习",
    "Web_FC_Layout_Save":                   "保存详情页三栏布局比例",
    "Web_AugS2_Chat_AI_Send":              "Chatbot AI 回复",

    # ── Quiz 相关操作 ──────────────────────────────────────────────────────────
    "FC_Web_Highlight_Color":               "Study Guide 框选高亮颜色",
    "FC_Web_Quiz_Overview":                 "Quiz 中点击查看做题记录",
    "FC_Web_Quiz_Overview_Select":          "Quiz Overview 点击具体题目",
    "FC_Web_Quiz_StartNew":                 "Quiz 点击 Start New Quiz",
    "FC_Web_CreateFailure_Retry_Prompt":    "Set 生成失败后弹出 Retry 提示",
    "FC_Web_CreateFailure_Retry_Select":    "Set 生成失败后点击 Retry",

    # ── 侧边栏 & 上传入口 ─────────────────────────────────────────────────────
    "Web_Sidebar_Toggle":                   "展开/收起侧边栏",
    "Web_Sidebar_Group_Toggle":             "侧边栏 Others 分组展开/收起",
    "Web_FC_Upload_Uploader_Audio":         "点击上传 Audio 类型",
    "Web_FC_Upload_Uploader_Txt":           "点击上传 Text 类型",
    "Web_FC_Upload_Uploader_PDF":           "点击上传 PDF 类型",
    "Web_FC_Upload_Uploader_PPT":           "点击上传 PPT 类型",
    "Web_FC_Upload_Uploader_Word":          "点击上传 Word 类型",
    "Web_FC_Upload_Uploader_YouTube":       "点击上传 YouTube 链接",
    "Web_FC_Upload_Uploader_Quizlet":       "点击上传 Quizlet 链接",
    "Flashcard_Web_Card_FirstAppear":       "Set 生成后第一张 Card 出现",

    # ── 用户调查 & 反馈 ───────────────────────────────────────────────────────
    "Flashcard_Web_Survey_Impression":      "用户调查弹窗曝光",
    "Flashcard_Web_Survey_Submit":          "用户来源归因弹窗提交",
    "Flashcard_Web_Survey2_Impression":     "用户调查子问题曝光",
    "Flashcard_Web_Survey2_Submit":         "用户调查子问题回答",
    "Web_EP_form_impression":               "EP 反馈弹窗曝光",
    "Web_EP_form_submit":                   "EP 反馈弹窗提交",
}


# ── 场景分组：把同一功能下的多个埋点聚合成一个"场景" ─────────────────────────────
# 同场景只展示一条（计数累加，取最高频事件作为代表）
AIO_SCENE_LABELS: dict[str, str] = {
    "ai_tutor":       "AI Tutor 语音对话",
    "live_session":   "Live Session 直播回放",
    "podcast":        "Podcast 播客",
    "mindmap":        "Mindmap 思维导图",
    "study_guide":    "Study Guide 学习资料",
    "exam_predictor": "Exam Predictor 考题预测",
    "ai_note":        "AI Note 录音笔记",
    "reference":      "Reference 参考资料",
    "flashcard_quiz": "Flashcard Quiz 测验",
    "flashcard_learn":"Flashcard 学习模式",
    "learning_path":  "Learning Path 学习路径",
    "deck":           "Deck 牌组管理",
    "upload":         "上传/导入文件",
    "onboarding":     "新手引导",
    "paywall":        "升级/付费触点",
    "home_browse":    "首页/仪表盘浏览",
    "ai_explain":     "AI 解释/Ask Solvi",
    "cheat_sheet":    "Cheat Sheet",
}


def _get_scene_key(event_name: str) -> str:
    """根据事件名推断所属功能场景，返回 scene key。"""
    n = event_name.upper()

    # 具体功能优先匹配
    if "AITUTOR" in n or "AI_TUTOR" in n:
        return "ai_tutor"
    if "LIVESESSION" in n or "LIVE_SESSION" in n:
        return "live_session"
    if "PODCAST" in n:
        return "podcast"
    if "_MM_" in n:
        return "mindmap"
    if "_SG_" in n:
        return "study_guide"
    # Cheat Sheet（EP 下的子功能，比 EP 更具体）
    if "_CS_" in n and ("_EP_" in n or "CHEAT" in n):
        return "cheat_sheet"
    if "_EP_" in n or n.startswith("WEB_EP_"):
        return "exam_predictor"
    if "WEB_NOTE" in n or "FC_WEB_NOTE" in n or "_NOTE_" in n:
        return "ai_note"
    if "_REFERENCE_" in n:
        return "reference"
    # AI 解释 / Ask Solvi
    if "TOOLBAR_ASK" in n or "ASK_SOLVI" in n or "_AI_EXPLAIN" in n or "_CRD_AI_" in n:
        return "ai_explain"
    # Quiz / Practice（比 Flashcard learn 更具体）
    if "QUIZ" in n or "PRACTICE" in n:
        return "flashcard_quiz"
    # Flashcard 学习模式（各种 learn/card 事件）
    if any(x in n for x in ["_LRN_", "_LEARN_", "_CRD_LRN", "_CRD_DSH", "_CARD_"]):
        return "flashcard_learn"
    if "MASTERY" in n or "_PATH_" in n or "_PATHNODE" in n:
        return "learning_path"
    if "_DECK_" in n:
        return "deck"
    if "UPLOAD" in n:
        return "upload"
    if "ONBOARDING" in n:
        return "onboarding"
    if "PAYWALL" in n or "UPGRADE" in n or "SUBSCRIBE" in n:
        return "paywall"
    if "_HOME_" in n or "_DSH_" in n or "DASHBOARD" in n:
        return "home_browse"

    # 兜底：每个事件自成一"场景"
    return event_name


def enrich_top_features(raw_str: str) -> list[tuple[str, str, str, int]]:
    """
    解析 top_features 字符串，对同场景的埋点去重聚合，附上事件名和描述。

    raw_str 格式: "event_name×count,event_name×count,..."

    返回（最多 6 个场景，按总计数降序排列）:
        [(scene_label, repr_event_name, repr_event_desc, total_scene_count), ...]

    去重规则：
    - 同一 scene_key 下的多个事件，计数累加
    - 以单次计数最高的事件作为代表（展示其事件名和描述）
    """
    if not raw_str:
        return []

    # ① 解析原始字符串，过滤未在埋点表中定义的事件
    parsed: list[tuple[str, int]] = []
    for part in raw_str.split(","):
        part = part.strip()
        if "×" not in part:
            continue
        name, cnt_str = part.rsplit("×", 1)
        name = name.strip()
        if name not in AIO_EVENT_DEFINITIONS:
            continue
        try:
            cnt = int(cnt_str.strip())
        except ValueError:
            continue
        parsed.append((name, cnt))

    if not parsed:
        return []

    # ② 按场景分组
    # scene_key → {"total": int, "repr_event": str, "repr_cnt": int}
    groups: dict[str, dict] = {}
    for name, cnt in parsed:
        key = _get_scene_key(name)
        if key not in groups:
            groups[key] = {"total": 0, "repr_event": name, "repr_cnt": 0}
        groups[key]["total"] += cnt
        if cnt > groups[key]["repr_cnt"]:
            groups[key]["repr_cnt"] = cnt
            groups[key]["repr_event"] = name

    # ③ 过滤"每次登录必现"的背景噪声场景和事件
    NOISE_SCENES = {"onboarding", "learning_path", "home_browse"}
    NOISE_EVENTS = {"Web_Home", "Web_V_quiz-home", "FC_Web_AIO_Home_View", "Web_FC_Section_Impression"}

    # 纯曝光/展示类埋点关键词（用户没做任何主动操作）
    PASSIVE_KEYWORDS = (
        "impression", "_appear", "_view", "_show", "loading_view",
        "曝光", "出现", "展示", "加载中"
    )

    def _is_passive(event_name: str) -> bool:
        n = event_name.lower()
        desc = AIO_EVENT_DEFINITIONS.get(event_name, "").lower()
        return any(kw in n or kw in desc for kw in PASSIVE_KEYWORDS)

    groups = {
        k: v for k, v in groups.items()
        if k not in NOISE_SCENES
        and v["repr_event"] not in NOISE_EVENTS
        and not _is_passive(v["repr_event"])
    }

    # ④ 排序（按总计数降序），取前 6 个场景
    sorted_groups = sorted(groups.items(), key=lambda x: x[1]["total"], reverse=True)[:6]

    results = []
    for scene_key, info in sorted_groups:
        repr_event = info["repr_event"]
        desc = AIO_EVENT_DEFINITIONS.get(repr_event, repr_event)
        scene_label = AIO_SCENE_LABELS.get(scene_key, scene_key)
        results.append((scene_label, repr_event, desc, info["total"]))

    return results
