# Google Ads API 设置指南

## 概述

本文档介绍如何获取和配置 Google Ads API 凭证，以便使用 Google Ads Skill。

## 前提条件

1. **Google Ads 账户** - 有效的 Google Ads 账户
2. **Google Cloud 项目** - 用于管理 API 访问
3. **开发者访问** - Google Ads API 需要开发者令牌

## 步骤 1: 创建 Google Cloud 项目

### 1.1 访问 Google Cloud Console
1. 打开 [Google Cloud Console](https://console.cloud.google.com/)
2. 使用你的 Google 账户登录
3. 点击 "创建新项目" 或选择现有项目

### 1.2 启用 Google Ads API
1. 在左侧菜单中，点击 "API 和服务" > "库"
2. 搜索 "Google Ads API"
3. 点击 "Google Ads API"
4. 点击 "启用"

## 步骤 2: 创建 OAuth 2.0 凭证

### 2.1 配置 OAuth 同意屏幕
1. 进入 "API 和服务" > "OAuth 同意屏幕"
2. 选择用户类型（内部或外部）
3. 填写必要信息：
   - 应用名称
   - 用户支持电子邮件
   - 授权域名
4. 点击 "保存并继续"

### 2.2 创建凭据
1. 进入 "API 和服务" > "凭据"
2. 点击 "创建凭据" > "OAuth 客户端 ID"
3. 选择应用类型：
   - **Web 应用**（推荐用于服务器端使用）
   - **桌面应用**（用于本地开发）
4. 填写名称
5. 添加授权重定向 URI：
   - Web 应用：`https://developers.google.com/oauthplayground`
   - 本地开发：`http://localhost:8080/callback`
6. 点击 "创建"

### 2.3 获取客户端 ID 和密钥
创建成功后，你会看到：
- **客户端 ID**：`xxxxxxxxxxxx-xxxxxxxxxxxx.apps.googleusercontent.com`
- **客户端密钥**：`xxxxxxxxxxxxxxxxxxxxxxxx`

**重要**：保存好客户端密钥，它只会显示一次。

## 步骤 3: 获取开发者令牌

### 3.1 访问 Google Ads UI
1. 登录 [Google Ads](https://ads.google.com/)
2. 点击右上角 "工具和设置" > "API Center"

### 3.2 申请开发者令牌
1. 如果还没有开发者令牌，点击 "申请访问权限"
2. 填写申请表单：
   - 公司名称
   - 目的描述
   - 预计调用量
3. 提交申请

**注意**：新账户的开发者令牌可能需要 24-48 小时才能批准。

## 步骤 4: 安装 Python 库

```bash
pip install google-ads pandas matplotlib requests
```

## 步骤 5: 配置认证

### 5.1 创建配置文件

复制模板配置文件：

```bash
cp assets/config_template.yaml ~/.google-ads-config.yaml
```

### 5.2 编辑配置文件

```yaml
google_ads:
  client_id: "你的客户端ID.apps.googleusercontent.com"
  client_secret: "你的客户端密钥"
  refresh_token: "你的刷新令牌"
  developer_token: "你的开发者令牌"
  login_customer_id: "你的客户ID"
```

### 5.3 获取刷新令牌

使用 OAuth 2.0 Playground：

1. 打开 [OAuth 2.0 Playground](https://developers.google.com/oauthplayground/)
2. 点击右下角齿轮图标，勾选 "Use your own OAuth credentials"
3. 输入你的客户端 ID 和客户端密钥
4. 在左侧输入以下范围：
   ```
   https://www.googleapis.com/auth/googleads
   ```
5. 点击 "Authorize APIs"
6. 授权后，点击 "Exchange authorization code for tokens"
7. 复制 **Refresh Token**

## 步骤 6: 验证配置

运行以下命令验证配置：

```bash
python scripts/main.py overview
```

如果配置正确，你会看到账户概览信息。

## 常见问题

### Q: 收到 "Developer token is not approved" 错误
A: 开发者令牌需要 Google 批准。通常需要 24-48 小时。

### Q: 收到 "Authentication failed" 错误
A: 检查以下内容：
- 客户端 ID 和密钥是否正确
- OAuth 同意屏幕是否配置
- 刷新令牌是否有效

### Q: 收到 "Quota exceeded" 错误
A: 你已达到 API 配额限制。可以：
- 减少请求频率
- 申请提高配额
- 使用批量查询

### Q: 如何找到客户 ID（Customer ID）？
A: 在 Google Ads UI 中，点击右上角 "工具和设置" > "账号" > "账号信息"，即可看到客户 ID。

## 安全建议

1. **不要提交凭证到版本控制** - 添加 `.gitignore`
2. **使用环境变量** - 对于生产环境
3. **定期轮换密钥** - 定期更新客户端密钥和刷新令牌
4. **限制 API 访问** - 只授权必要的范围

### .gitignore 示例
```
# Google Ads 凭证
*.yaml
*.json
.env
credentials.*
```

## 环境变量配置（可选）

除了配置文件，你也可以使用环境变量：

```bash
export GOOGLE_ADS_CLIENT_ID="your-client-id"
export GOOGLE_ADS_CLIENT_SECRET="your-client-secret"
export GOOGLE_ADS_REFRESH_TOKEN="your-refresh-token"
export GOOGLE_ADS_DEVELOPER_TOKEN="your-developer-token"
export GOOGLE_ADS_LOGIN_CUSTOMER_ID="your-customer-id"
```

## 相关链接

- [Google Ads API 文档](https://developers.google.com/google-ads/api/docs/start)
- [OAuth 2.0 指南](https://developers.google.com/google-ads/api/docs/oauth)
- [API 配额](https://developers.google.com/google-ads/api/guides/quota)
- [Google Cloud Console](https://console.cloud.google.com/)