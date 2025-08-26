
# 有点奇怪，验证一下,再试一下
# 学生信息管理HTTP API服务

## 简介

👋 欢迎使用学生信息管理HTTP API服务！

这是一个基于Python内置`http.server`模块的RESTful API服务，提供学生信息表的查询和写入功能。

## 功能特性

- 🚀 基于Python内置http.server模块，无需额外框架
- 📋 完整的RESTful API接口
- 📊 支持学生信息的增删改查操作
- 🔍 支持按姓名搜索学生
- ✅ 完整的错误处理和输入验证
- 🌐 支持CORS跨域请求
- 📝 详细的日志记录

## 系统要求

- Python 3.6+
- MySQL服务器（本地运行）
- mysql-connector-python模块
- requests模块（用于测试）

## 数据库配置

- **服务器**: localhost
- **用户名**: root
- **密码**: Test@666
- **数据库名**: student_db
- **表名**: student_info

## 安装依赖

```bash
pip3 install mysql-connector-python requests
```

## 快速开始

### 1. 启动数据库服务

首先确保MySQL服务运行，然后创建数据库和表：

```bash
python3 database_setup.py
```

### 2. 启动HTTP服务

```bash
python3 http_server.py
```

服务将在 `http://localhost:8080` 启动。

### 3. 测试API

```bash
python3 test_api.py
```

## API接口文档

### 基础信息

- **服务地址**: http://localhost:8080
- **内容类型**: application/json
- **字符编码**: UTF-8

### API端点

#### 1. 获取API信息
```
GET /
```

**响应示例**:
```json
{
  "message": "学生信息管理API服务",
  "version": "1.0.0",
  "endpoints": {
    "GET /api/students": "获取所有学生信息",
    "GET /api/students/<id>": "根据ID获取学生信息",
    "POST /api/students": "添加新学生",
    "PUT /api/students/<id>": "更新学生信息",
    "DELETE /api/students/<id>": "删除学生",
    "GET /api/students/search?keyword=<keyword>": "搜索学生"
  }
}
```

#### 2. 获取所有学生
```
GET /api/students
```

**响应示例**:
```json
{
  "success": true,
  "data": [
    {
      "student_id": 1,
      "student_name": "张三",
      "student_age": 20,
      "created_at": "2024-01-01 10:00:00"
    }
  ],
  "count": 1,
  "message": "成功获取 1 条学生记录"
}
```

#### 3. 获取指定学生
```
GET /api/students/{id}
```

**参数**:
- `id`: 学生ID（整数）

**响应示例**:
```json
{
  "success": true,
  "data": {
    "student_id": 1,
    "student_name": "张三",
    "student_age": 20,
    "created_at": "2024-01-01 10:00:00"
  },
  "message": "成功获取学生信息"
}
```

#### 4. 添加新学生
```
POST /api/students
```

**请求体**:
```json
{
  "name": "新学生",
  "age": 20
}
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "student_id": 2,
    "student_name": "新学生",
    "student_age": 20
  },
  "message": "成功添加学生: 新学生"
}
```

#### 5. 更新学生信息
```
PUT /api/students/{id}
```

**参数**:
- `id`: 学生ID（整数）

**请求体**:
```json
{
  "name": "更新后的姓名",
  "age": 21
}
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "student_id": 1
  },
  "message": "成功更新学生ID 1 的信息"
}
```

#### 6. 删除学生
```
DELETE /api/students/{id}
```

**参数**:
- `id`: 学生ID（整数）

**响应示例**:
```json
{
  "success": true,
  "data": {
    "student_id": 1
  },
  "message": "成功删除学生ID 1"
}
```

#### 7. 搜索学生
```
GET /api/students/search?keyword={keyword}
```

**参数**:
- `keyword`: 搜索关键词

**响应示例**:
```json
{
  "success": true,
  "data": [
    {
      "student_id": 1,
      "student_name": "张三",
      "student_age": 20,
      "created_at": "2024-01-01 10:00:00"
    }
  ],
  "count": 1,
  "message": "搜索关键词 \"张\" 找到 1 条记录"
}
```

## 使用requests库测试

### 基本使用示例

```python
import requests
import json

# 基础URL
BASE_URL = "http://localhost:8080"

# 获取所有学生
response = requests.get(f"{BASE_URL}/api/students")
students = response.json()
print(json.dumps(students, indent=2, ensure_ascii=False))

# 添加新学生
new_student = {
    "name": "测试学生",
    "age": 20
}
response = requests.post(
    f"{BASE_URL}/api/students",
    json=new_student,
    headers={'Content-Type': 'application/json'}
)
result = response.json()
print(json.dumps(result, indent=2, ensure_ascii=False))

# 更新学生信息
update_data = {
    "name": "更新后的姓名",
    "age": 21
}
response = requests.put(
    f"{BASE_URL}/api/students/1",
    json=update_data,
    headers={'Content-Type': 'application/json'}
)

# 删除学生
response = requests.delete(f"{BASE_URL}/api/students/1")

# 搜索学生
response = requests.get(f"{BASE_URL}/api/students/search?keyword=张")
```

### 错误处理

```python
import requests

try:
    response = requests.get(f"{BASE_URL}/api/students/99999")
    if response.status_code == 404:
        print("学生不存在")
    elif response.status_code == 200:
        print("学生存在")
except requests.exceptions.RequestException as e:
    print(f"请求失败: {e}")
```

## 测试工具

项目包含完整的测试工具，支持三种测试模式：

### 1. 自动测试
```bash
python3 test_api.py
# 选择 1
```

### 2. 交互式测试
```bash
python3 test_api.py
# 选择 2
```

可用命令：
- `list` - 获取所有学生
- `add <name> <age>` - 添加新学生
- `get <id>` - 获取指定学生
- `update <id> <name> <age>` - 更新学生信息
- `delete <id>` - 删除学生
- `search <keyword>` - 搜索学生

### 3. 性能测试
```bash
python3 test_api.py
# 选择 3
```

## 错误码说明

| 状态码 | 说明 |
|--------|------|
| 200 | 请求成功 |
| 201 | 创建成功 |
| 400 | 请求参数错误 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

## 注意事项

- 确保MySQL服务器正在运行
- 确保数据库连接配置正确
- 年龄字段必须是1-150之间的整数
- 姓名字段不能为空
- 所有请求和响应都使用UTF-8编码

## 故障排除

### 连接错误
1. 检查MySQL服务是否运行
2. 验证数据库连接配置
3. 确认防火墙设置

### 权限错误
1. 确保root用户有足够权限
2. 检查数据库和表的访问权限

### 服务启动失败
1. 检查端口5000是否被占用
2. 确认Python版本兼容性
3. 检查依赖模块是否正确安装 