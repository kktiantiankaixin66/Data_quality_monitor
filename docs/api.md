# API文档

## 概述

数据质量监控平台提供了一组RESTful API接口，用于管理数据源、质量规则、检查结果和告警信息。所有API接口都以`/api`开头，使用JSON格式进行数据交换。

## 通用约定

### 请求格式

- 所有请求都使用JSON格式
- 需要在请求头中设置`Content-Type: application/json`
- 分页请求参数：`page`（页码，默认1）和`per_page`（每页数量，默认10）

### 响应格式

```json
{
  "code": 200,
  "message": "成功",
  "data": {}
}
```

### 错误处理

```json
{
  "code": 400,
  "message": "错误信息",
  "errors": []
}
```

## 数据源管理API

### 获取所有数据源

**请求**
- URL: `/api/data_sources`
- 方法: `GET`
- 参数:
  - `page`: 页码，默认1
  - `per_page`: 每页数量，默认10

**响应**
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "items": [
      {
        "id": 1,
        "name": "测试数据源",
        "type": "MySQL",
        "host": "localhost",
        "port": 3306,
        "database_name": "test_db",
        "username": "root",
        "created_at": "2023-06-01T12:00:00",
        "updated_at": "2023-06-01T12:00:00"
      }
    ],
    "total": 1,
    "page": 1,
    "per_page": 10
  }
}
```

### 获取单个数据源

**请求**
- URL: `/api/data_sources/{id}`
- 方法: `GET`

**响应**
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "id": 1,
    "name": "测试数据源",
    "type": "MySQL",
    "host": "localhost",
    "port": 3306,
    "database_name": "test_db",
    "username": "root",
    "created_at": "2023-06-01T12:00:00",
    "updated_at": "2023-06-01T12:00:00"
  }
}
```

### 创建数据源

**请求**
- URL: `/api/data_sources`
- 方法: `POST`
- 数据:
```json
{
  "name": "测试数据源",
  "type": "MySQL",
  "host": "localhost",
  "port": 3306,
  "database_name": "test_db",
  "username": "root",
  "password": "password"
}
```

**响应**
```json
{
  "code": 201,
  "message": "创建成功",
  "data": {
    "id": 1,
    "name": "测试数据源",
    "type": "MySQL",
    "host": "localhost",
    "port": 3306,
    "database_name": "test_db",
    "username": "root",
    "created_at": "2023-06-01T12:00:00",
    "updated_at": "2023-06-01T12:00:00"
  }
}
```

### 更新数据源

**请求**
- URL: `/api/data_sources/{id}`
- 方法: `PUT`
- 数据:
```json
{
  "name": "更新后的数据源",
  "host": "newhost.example.com"
}
```

**响应**
```json
{
  "code": 200,
  "message": "更新成功",
  "data": {
    "id": 1,
    "name": "更新后的数据源",
    "type": "MySQL",
    "host": "newhost.example.com",
    "port": 3306,
    "database_name": "test_db",
    "username": "root",
    "created_at": "2023-06-01T12:00:00",
    "updated_at": "2023-06-02T12:00:00"
  }
}
```

### 删除数据源

**请求**
- URL: `/api/data_sources/{id}`
- 方法: `DELETE`

**响应**
```json
{
  "code": 200,
  "message": "删除成功"
}
```

### 测试数据源连接

**请求**
- URL: `/api/data_sources/{id}/test`
- 方法: `POST`

**响应**
```json
{
  "code": 200,
  "message": "测试成功",
  "data": {
    "success": true,
    "message": "成功连接到数据源: 测试数据源"
  }
}
```

### 获取数据源表列表

**请求**
- URL: `/api/data_sources/{id}/tables`
- 方法: `GET`

**响应**
```json
{
  "code": 200,
  "message": "成功",
  "data": [
    {
      "table_name": "users",
      "table_type": "BASE TABLE"
    },
    {
      "table_name": "orders",
      "table_type": "BASE TABLE"
    }
  ]
}
```

### 获取表列信息

**请求**
- URL: `/api/data_sources/{id}/tables/{table_name}/columns`
- 方法: `GET`

**响应**
```json
{
  "code": 200,
  "message": "成功",
  "data": [
    {
      "column_name": "id",
      "data_type": "int",
      "column_type": "int(11)",
      "is_nullable": "NO",
      "column_default": null
    },
    {
      "column_name": "name",
      "data_type": "varchar",
      "column_type": "varchar(255)",
      "is_nullable": "NO",
      "column_default": null
    }
  ]
}
```

### 刷新数据源表列表

**请求**
- URL: `/api/data_sources/{id}/refresh_tables`
- 方法: `POST`

**响应**
```json
{
  "code": 200,
  "message": "刷新成功",
  "data": {
    "success": true,
    "message": "表列表刷新完成",
    "added": 2,
    "updated": 5,
    "removed": 1
  }
}
```

## 质量规则API

### 获取所有规则

**请求**
- URL: `/api/quality_rules`
- 方法: `GET`
- 参数:
  - `page`: 页码，默认1
  - `per_page`: 每页数量，默认10
  - `enabled`: 可选，筛选启用的规则

**响应**
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "items": [
      {
        "id": 1,
        "rule_name": "用户ID唯一性检查",
        "data_source_id": 1,
        "data_table": "users",
        "check_type": "uniqueness",
        "check_column": "user_id",
        "expected_value": null,
        "operator": null,
        "enabled": true,
        "created_at": "2023-06-01T12:00:00",
        "updated_at": "2023-06-01T12:00:00"
      }
    ],
    "total": 1,
    "page": 1,
    "per_page": 10
  }
}
```

### 获取单个规则

**请求**
- URL: `/api/quality_rules/{id}`
- 方法: `GET`

**响应**
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "id": 1,
    "rule_name": "用户ID唯一性检查",
    "data_source_id": 1,
    "data_table": "users",
    "check_type": "uniqueness",
    "check_column": "user_id",
    "expected_value": null,
    "operator": null,
    "enabled": true,
    "created_at": "2023-06-01T12:00:00",
    "updated_at": "2023-06-01T12:00:00"
  }
}
```

### 创建规则

**请求**
- URL: `/api/quality_rules`
- 方法: `POST`
- 数据:
```json
{
  "rule_name": "邮箱字段完整性检查",
  "data_source_id": 1,
  "data_table": "users",
  "check_type": "completeness",
  "check_column": "email",
  "expected_value": 0,
  "operator": "<=",
  "enabled": true
}
```

**响应**
```json
{
  "code": 201,
  "message": "创建成功",
  "data": {
    "id": 2,
    "rule_name": "邮箱字段完整性检查",
    "data_source_id": 1,
    "data_table": "users",
    "check_type": "completeness",
    "check_column": "email",
    "expected_value": "0",
    "operator": "<=",
    "enabled": true,
    "created_at": "2023-06-02T12:00:00",
    "updated_at": "2023-06-02T12:00:00"
  }
}
```

### 更新规则

**请求**
- URL: `/api/quality_rules/{id}`
- 方法: `PUT`
- 数据:
```json
{
  "enabled": false,
  "expected_value": 5
}
```

**响应**
```json
{
  "code": 200,
  "message": "更新成功",
  "data": {
    "id": 2,
    "rule_name": "邮箱字段完整性检查",
    "data_source_id": 1,
    "data_table": "users",
    "check_type": "completeness",
    "check_column": "email",
    "expected_value": "5",
    "operator": "<=",
    "enabled": false,
    "created_at": "2023-06-02T12:00:00",
    "updated_at": "2023-06-03T12:00:00"
  }
}
```

### 删除规则

**请求**
- URL: `/api/quality_rules/{id}`
- 方法: `DELETE`

**响应**
```json
{
  "code": 200,
  "message": "删除成功"
}
```

### 执行规则

**请求**
- URL: `/api/quality_rules/{id}/execute`
- 方法: `POST`

**响应**
```json
{
  "code": 200,
  "message": "执行成功",
  "data": {
    "id": 1,
    "rule_id": 1,
    "data_source_id": 1,
    "data_table": "users",
    "check_time": "2023-06-03T12:00:00",
    "status": "passed",
    "actual_value": "1000",
    "expected_value": null,
    "error_message": null,
    "error_details": null,
    "created_at": "2023-06-03T12:00:00"
  }
}
```

### 执行所有规则

**请求**
- URL: `/api/quality_rules/execute_all`
- 方法: `POST`
- 参数:
  - `enabled_only`: 可选，仅执行启用的规则，默认true

**响应**
```json
{
  "code": 200,
  "message": "执行成功",
  "data": {
    "total": 5,
    "passed": 4,
    "failed": 1,
    "results": [
      {
        "rule_id": 1,
        "status": "passed"
      },
      {
        "rule_id": 2,
        "status": "failed",
        "error_message": "完整性检查失败"
      }
    ]
  }
}
```

## 检查结果API

### 获取所有检查结果

**请求**
- URL: `/api/check_results`
- 方法: `GET`
- 参数:
  - `page`: 页码，默认1
  - `per_page`: 每页数量，默认10
  - `start_date`: 开始日期，格式YYYY-MM-DD
  - `end_date`: 结束日期，格式YYYY-MM-DD
  - `status`: 可选，结果状态（passed, failed, error）

**响应**
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "items": [
      {
        "id": 1,
        "rule_id": 1,
        "rule_name": "用户ID唯一性检查",
        "data_source_id": 1,
        "data_source_name": "测试数据源",
        "data_table": "users",
        "check_time": "2023-06-03T12:00:00",
        "status": "passed",
        "actual_value": "1000",
        "expected_value": null,
        "error_message": null,
        "error_details": null,
        "created_at": "2023-06-03T12:00:00"
      }
    ],
    "total": 1,
    "page": 1,
    "per_page": 10
  }
}
```

### 获取单个检查结果

**请求**
- URL: `/api/check_results/{id}`
- 方法: `GET`

**响应**
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "id": 1,
    "rule_id": 1,
    "rule_name": "用户ID唯一性检查",
    "data_source_id": 1,
    "data_source_name": "测试数据源",
    "data_table": "users",
    "check_time": "2023-06-03T12:00:00",
    "status": "passed",
    "actual_value": "1000",
    "expected_value": null,
    "error_message": null,
    "error_details": null,
    "created_at": "2023-06-03T12:00:00"
  }
}
```

### 获取规则的检查结果

**请求**
- URL: `/api/check_results/rule/{rule_id}`
- 方法: `GET`
- 参数:
  - `page`: 页码，默认1
  - `per_page`: 每页数量，默认10

**响应**
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "items": [
      {
        "id": 1,
        "rule_id": 1,
        "rule_name": "用户ID唯一性检查",
        "check_time": "2023-06-03T12:00:00",
        "status": "passed",
        "actual_value": "1000",
        "created_at": "2023-06-03T12:00:00"
      }
    ],
    "total": 5,
    "page": 1,
    "per_page": 10
  }
}
```

### 获取检查结果汇总

**请求**
- URL: `/api/check_results/summary`
- 方法: `GET`
- 参数:
  - `start_date`: 开始日期，格式YYYY-MM-DD
  - `end_date`: 结束日期，格式YYYY-MM-DD

**响应**
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "total_checks": 100,
    "passed_checks": 95,
    "failed_checks": 3,
    "error_checks": 2,
    "pass_rate": 0.95,
    "status_distribution": {
      "passed": 95,
      "failed": 3,
      "error": 2
    },
    "check_type_distribution": {
      "uniqueness": 25,
      "completeness": 30,
      "accuracy": 20,
      "timeliness": 15,
      "consistency": 10
    }
  }
}
```

## 告警API

### 获取所有告警

**请求**
- URL: `/api/alerts`
- 方法: `GET`
- 参数:
  - `page`: 页码，默认1
  - `per_page`: 每页数量，默认10
  - `alert_status`: 可选，告警状态（unprocessed, processed, ignored）

**响应**
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "items": [
      {
        "id": 1,
        "rule_id": 1,
        "rule_name": "用户ID唯一性检查",
        "data_source_id": 1,
        "data_source_name": "测试数据源",
        "data_table": "users",
        "check_time": "2023-06-03T12:00:00",
        "alert_level": "failed",
        "alert_message": "数据质量检查失败: 发现重复的用户ID",
        "alert_status": "unprocessed",
        "created_at": "2023-06-03T12:00:00",
        "updated_at": "2023-06-03T12:00:00"
      }
    ],
    "total": 1,
    "page": 1,
    "per_page": 10
  }
}
```

### 获取单个告警

**请求**
- URL: `/api/alerts/{id}`
- 方法: `GET`

**响应**
```json
{
  "code": 200,
  "message": "成功",
  "data": {
    "id": 1,
    "rule_id": 1,
    "rule_name": "用户ID唯一性检查",
    "data_source_id": 1,
    "data_source_name": "测试数据源",
    "data_table": "users",
    "check_time": "2023-06-03T12:00:00",
    "alert_level": "failed",
    "alert_message": "数据质量检查失败: 发现重复的用户ID",
    "error_details": "详细错误信息...",
    "alert_status": "unprocessed",
    "created_at": "2023-06-03T12:00:00",
    "updated_at": "2023-06-03T12:00:00"
  }
}
```

### 更新告警状态

**请求**
- URL: `/api/alerts/{id}/status`
- 方法: `PUT`
- 数据:
```json
{
  "status": "processed"
}
```

**响应**
```json
{
  "code": 200,
  "message": "更新成功",
  "data": {
    "id": 1,
    "alert_status": "processed",
    "updated_at": "2023-06-04T12:00:00"
  }
}
```
