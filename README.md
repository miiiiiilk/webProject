# 基于 openGauss 的图书管理系统

## 一、项目简介

本项目基于 **Python Flask Web 框架** 与国产数据库 **openGauss**，实现了一个简易图书管理系统。
系统提供管理员登录后台，对图书信息进行新增、编辑、删除和列表查看操作，演示了 Web 应用通过数据库驱动访问 Docker 中运行的 openGauss 数据库的完整流程。

## 二、主要功能

### 1. 管理员登录与退出

* 管理员使用账号密码登录后台，登录成功后才可访问图书管理页面。
* 支持退出登录。

### 2. 图书信息管理

* **图书列表展示**：按表格形式显示所有图书的 ID、书名、作者、可借数量等信息。
* **新增图书**：通过表单录入书名、作者、出版社、出版年份、馆藏总数等信息。
* **编辑图书**：修改已存在图书的详细信息和当前可借数量。
* **删除图书**：删除不再使用的图书记录。

### 3. 数据库自动初始化

应用启动时自动检查数据库与表结构：

* 如果不存在 `library_db` 数据库，则自动创建；
* 如果不存在 `books`、`admins` 表，则自动创建；
* 当 `books` 表为空时自动插入若干测试数据，便于初次演示。

## 三、项目结构

```text
web新项目/
├─ docker-compose.yml         # Docker 编排文件（openGauss + Web）
└─ library_app/
   ├─ app.py                  # Flask 应用主程序（路由、数据库初始化等）
   ├─ requirements.txt        # Python 依赖列表
   ├─ Dockerfile              # Flask 应用镜像构建文件
   └─ templates/
      ├─ base.html            # 基础布局模板（导航栏等）
      ├─ books_list.html      # 图书列表页面
      ├─ book_form.html       # 新增/编辑图书表单
      └─ login.html           # 管理员登录页面
```

## 四、环境要求

**操作系统：**

* Windows（已安装 Docker Desktop），其他支持 Docker 的系统也可参考。

**软件依赖：**

* Docker 及 `docker-compose`
* Python 3.9+
* `pip` 包管理器

**Python 依赖**（通过 `requirements.txt` 安装）：

* Flask
* psycopg2
* Werkzeug 等

## 五、快速启动（本机运行 Flask）

### 1. 启动 openGauss 数据库容器

在项目根目录 `web新项目` 下执行：

```powershell
docker-compose up -d db
```

或者使用等价的 `docker run` 命令（如需要，可参考实验报告中的说明）。

### 2. 安装 Python 依赖

进入 `library_app` 目录：

```powershell
cd library_app
py -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 3. 启动 Flask 应用

在 `library_app` 目录中执行：

```powershell
py app.py
```

程序启动时会自动进行数据库初始化（创建 `library_db`、`books`、`admins` 表并插入示例图书数据）。

### 4. 访问系统

打开浏览器访问：

```text
http://localhost:5000/login
```

使用默认管理员账号登录后台。

## 六、默认账号信息

应用首次启动时会自动在 `admins` 表中插入一个默认管理员账号：

* **用户名**：`admin`
* **密码**：`admin123`

登录成功后即可访问图书列表页面，对图书进行增删改查操作。

## 七、注意事项

### 1. 安全说明

本仓库中的 `docker-compose.yml` 和 `app.py` 中使用的数据库密码为示例值：

```text
YourPassword123!
```

仅用于教学与演示。实际部署时，请修改为符合 openGauss 安全策略的强密码，并通过环境变量等方式进行管理。

### 2. 数据初始化

如需重新初始化数据库，可以删除容器及其数据卷后重新启动；
应用启动时会再次自动创建数据库和表结构，并插入示例图书数据。

### 3. 后续扩展

在当前基础上，可进一步扩展以下功能，使系统更贴近真实图书馆业务场景：

* 读者信息管理
* 借阅记录管理
* 权限分级等功能
