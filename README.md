# DeepSeek 余额监控（DeepSeek Balance Monitor）

Windows 系统托盘常驻小工具：**实时查询 DeepSeek API 账号余额**，余额变化自动通知，点击即可查看详情。后台隐藏运行，无终端窗口，占用内存约 30MB。

## 是什么 / 为什么

- DeepSeek 官方提供了余额查询接口（`GET https://api.deepseek.com/user/balance`），但没有桌面端实时提醒工具。
- 本工具把它做成常驻托盘：定时自动刷新，余额变化弹系统通知，鼠标一点看详情——不用每次打开网页。

## 功能

- 托盘常驻，后台隐藏运行（无黑框窗口）
- 默认每 30 分钟自动查询一次（可在 config.json 调整）
- 余额变化时弹出 Windows 系统通知
- 左键 / 菜单「查看余额」弹出余额详情（总额 / 赠送 / 充值）
- 菜单可开关自动刷新；「退出」完全退出

## 安装与使用

1. 安装依赖（Python 3.11 环境）：

   ```
   pip install pystray pillow requests
   ```

2. 复制配置并填入你的 DeepSeek API key：

   ```
   copy config.example.json config.json
   ```

   编辑 `config.json`：

   ```json
   {
     "api_key": "sk-你的DeepSeek密钥",
     "refresh_minutes": 30
   }
   ```

3. 启动（二选一）：

   - 双击 `start_balance_monitor.vbs`（推荐，后台无黑框）
   - 或命令行 `pythonw balance_monitor.py`

4. 托盘出现蓝色 ¥ 图标即运行中。退出：右键托盘 → 退出。

## 安全说明

- **API key 只保存在本地 `config.json`**（已被 .gitignore 排除，不会进 git）；程序只向 `api.deepseek.com` 官方接口发送请求。
- key 请妥善保管：任何拿到你 key 的人都能花你的余额。
- 本工具只做余额查询，不做任何其他请求。

## 内存占用

- 常驻进程（pythonw + pystray + requests）：约 **25–40MB**。
- 若不需要常驻，可改用官方网页 https://platform.deepseek.com 或一行命令查询：
  `curl https://api.deepseek.com/user/balance -H "Authorization: Bearer 你的key"`

## 技术栈

Python 3 + pystray（托盘）+ Pillow（图标）+ requests（HTTP）+ tkinter（弹窗，Python 自带）。

## 协议

MIT
