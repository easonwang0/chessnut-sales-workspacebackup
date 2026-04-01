# Meta (Facebook/Instagram) 官方 API 接入指南（用于客诉与舆情监控）

本文档指导您如何从 Meta 开发者后台获取合法的 API 访问全限以监控指定的 Facebook 和 Instagram 商业账号的评论与私信。

## 第一阶段：准备工作 (账号基础配置)
1. **确认 IG 账号类型**：确保您的 Instagram 账号是**专业/商业账号 (Professional/Business Account)**。
2. **确认绑定关系**：该 Instagram 账号必须已关联到你们的 **Facebook 公共主页 (Facebook Page)**。
   * *(如未绑定，请在手机版 Instagram 侧边栏菜单 -> 设置 -> 账号 -> 切换为专业账号，并选择“关联到 Facebook 公共主页”。)*

## 第二阶段：在 Meta 开发者后台创建应用
1. 访问 **[Meta for Developers](https://developers.facebook.com/)**，使用拥有该 Facebook 公共主页管理员权限的个人 Facebook 账号登录。
2. 点击右上角的 **“我的应用 (My Apps)”** -> 点击绿色的 **“创建应用 (Create App)”** 按钮。
3. 选择应用类型：选择 **“业务 (Business)”** （由于我们要拉取主页消息和评论，Business 权限最适合）。点击下一步。
4. 填写应用名称（例如填入 `Chessnut PR Monitor`），填好管理员联系邮箱，点击 **“创建应用 (Create app)”**。

## 第三阶段：添加产品
在应用创建成功后的控制面板（Dashboard）中：
1. 向下滚动产品列表，找到 **“Facebook 登录 (Facebook Login for Business)”**，点击 **“设置 (Set Up)”**。
2. 回到 Dashboard，找到 **“Messenger”** 或 **“Instagram Graph API”**，同样点击 **“设置 (Set Up)”**。这一步是为了激活我们可以读取社交媒体互动数据的接口。

## 第四阶段：生成核心访问口令 (Access Token)
我们要生成一个“系统级长效 Token”，以便脚本每天能静默拉取数据。

1. 在左侧菜单栏找到 **“图谱 API 探索工具 (Graph API Explorer)”** （通常在“工具 (Tools)”菜单下）。
2. 在该页面的右侧面板配置以下内容：
   * **Meta 应用 (Meta App)**：选择你刚刚创建的 `Chessnut PR Monitor`。
   * **用户或公共主页 (User or Page)**：下拉菜单里，选择 **“获取主页访问口令 (Get Page Access Token)”**。
   * *(此时会弹出 Facebook 请求授权的登录窗口，请勾选您管理的 Chessnut Facebook 主页和关联的 IG 账号，允许全部相关权限)*。
   * 授权完成后，此处的下拉框将自动变成你选择的 **Chessnut Facebook 主页名字**。
3. **添加核心权限 (Add Permissions)**：在下方的“权限 (Permissions)”搜索框中，必须添加以下权限：
   * `pages_show_list`
   * `pages_messaging` （读取 FB 私信）
   * `pages_manage_metadata`
   * `pages_read_engagement` （读取 FB 帖子的评论）
   * `instagram_basic` （读取 IG 基础信息）
   * `instagram_manage_comments` （读取 IG 评论）
   * `instagram_manage_messages` （读取 IG 私信）
4. 权限添加完毕后，点击蓝色的 **“生成访问口令 (Generate Access Token)”** 按钮（如需再次确认授权，请点同意）。
5. **转换为长效 Token（极其重要）**：刚生成的 Token 只有几小时到一天的有效期。点击这串 Token 旁边的小蓝色感叹号 `ℹ️`（Info 图标），在弹出的信息框下方点击 **“在访问口令工具中打开 (Open in Access Token Tool)”**。
6. 在新打开的页面最底部，点击蓝色的 **“延长访问口令有效期 (Extend Access Token)”** 按钮。此时系统会生成一串全新的、长达 60 天以上或永久有效的 Token。**请立刻复制并妥善保存这串新的超长代码。**

## 第五阶段：获取必备的 ID 参数
回到刚刚的 **“图谱 API 探索工具 (Graph API Explorer)”** 页面。
1. 在顶部的请求 URL 输入框内（紧挨着 `GET` 和版本号 `v19.0`/`v20.0`），输入：
   `me?fields=id,instagram_business_account`
2. 点击右侧的 **“提交 (Submit)”** 按钮。
3. 下方输出框会返回一段类似如下的 JSON 代码：
   ```json
   {
     "id": "123456789012345", 
     "instagram_business_account": {
       "id": "987654321098765"
     }
   }
   ```
   * 这里的第一个 `"id"` 是你的 **Facebook Page ID**。
   * 第二个在 `instagram_business_account` 内部的是你的 **Instagram Business Account ID**。

---

## ✅ 最终提交清单
配置完成后，请将以下 3 条信息发送给你的 AI 助理（直接在对话框粘贴即可）：

1. **长效 Access Token** (从第四阶段第6步获取的超长字符串，通常以 `EAA` 或 `EGA` 开头)
2. **Facebook Page ID** (第五阶段获取的纯数字)
3. **Instagram Business Account ID** (第五阶段获取的纯数字)

收到这三条信息后，AI 助理将自动为你升级 `pr_monitor.py` 并对接社媒内部的负面预警。