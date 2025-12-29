# 数据质量监控平台

一个基于Airflow、Python、MySQL和ECharts的数据质量监控平台，用于确保数据的准确性、完整性和一致性。

## 功能特性

### 核心功能
- **数据质量检查**：支持多种数据质量规则（完整性、准确性、一致性、唯一性、及时性）
- **自动调度**：基于Airflow的任务调度系统，支持定时执行质量检查
- **可视化仪表板**：使用ECharts创建直观的数据质量监控仪表板
- **告警通知**：支持邮件告警，及时通知数据质量问题
- **数据连接管理**：支持MySQL数据源的连接配置、测试和表同步

### 数据质量规则
- **完整性检查**：检查数据是否完整，如缺失值、空值检查
- **准确性检查**：检查数据是否准确，如范围检查、格式检查
- **一致性检查**：检查数据是否一致，如跨表关联检查
- **唯一性检查**：检查数据是否唯一，如主键唯一性检查
- **及时性检查**：检查数据是否及时更新，如时间戳检查

## 技术栈

- **后端框架**：Flask
- **数据存储**：MySQL
- **任务调度**：Apache Airflow
- **数据处理**：Pandas、NumPy
- **可视化**：ECharts
- **配置管理**：ConfigParser

## 项目结构

```
data_quality_monitor/
├── config/                 # 配置文件目录
│   ├── config.ini         # 主配置文件
│   └── logging.ini        # 日志配置文件
├── dags/                  # Airflow DAG目录
│   └── data_quality_dag.py  # 数据质量监控DAG
├── docs/                  # 文档目录
│   └── schema.sql         # 数据库表结构
├── logs/                  # 日志文件目录
├── src/                   # 源代码目录
│   ├── connectors/        # 数据源连接器
│   │   └── __init__.py    # 连接器实现
│   ├── engine/            # 规则引擎
│   │   └── quality_engine.py  # 质量规则引擎
│   ├── managers/          # 管理模块
│   │   ├── __init__.py    # 管理模块初始化
│   │   ├── alert_manager.py   # 告警管理器
│   │   └── connection_manager.py  # 连接管理器
│   ├── models/            # 数据模型
│   │   └── __init__.py    # SQLAlchemy模型定义
│   └── utils/             # 工具函数
│       └── __init__.py    # 数据库连接等工具函数
├── web/                   # Web应用目录
│   ├── backend/           # 后端API
│   │   ├── app.py         # Flask应用入口
│   │   ├── config.py      # 后端配置
│   │   └── routes/        # API路由
│   └── frontend/          # 前端页面
│       └── index.html     # ECharts可视化仪表板
├── main.py                # 主入口
└── requirements.txt       # 依赖包
```

## 快速开始

### 环境要求
- Python 3.8+
- MySQL 5.7+
- Apache Airflow 2.7.0+

### 安装步骤

1. **安装依赖包**
   ```bash
   pip install -r requirements.txt
   ```

2. **配置数据库**
   - 创建MySQL数据库
   - 导入数据库表结构
   ```bash
   mysql -u root -p < docs/schema.sql
   ```

3. **配置Airflow**
   - 设置Airflow家目录
   - 初始化Airflow数据库
   ```bash
   export AIRFLOW_HOME=$(pwd)
   airflow db init
   ```

4. **启动服务**
   - 启动Airflow Web服务器
   ```bash
   airflow webserver -p 8080
   ```
   - 启动Airflow调度器
   ```bash
   airflow scheduler
   ```
   - 启动数据质量监控Web应用
   ```bash
   cd web/backend
   python app.py
   ```

## 使用说明

### 1. 数据源配置

1. 通过API添加数据源配置
   ```bash
   curl -X POST -H "Content-Type: application/json" -d '{"name":"测试数据源","type":"MySQL","host":"localhost","port":3306,"database_name":"test_db","username":"root","password":"password"}' http://localhost:5000/api/data_sources
   ```

2. 测试数据源连接
   ```bash
   curl -X POST http://localhost:5000/api/data_sources/1/test
   ```

3. 刷新数据源中的表列表
   ```bash
   curl -X POST http://localhost:5000/api/data_sources/1/refresh_tables
   ```

### 2. 创建质量规则

1. 添加质量规则
   ```bash
   curl -X POST -H "Content-Type: application/json" -d '{"rule_name":"用户ID唯一性检查","data_source_id":1,"data_table":"users","check_type":"uniqueness","check_column":"user_id","enabled":true}' http://localhost:5000/api/quality_rules
   ```

2. 执行规则检查
   ```bash
   curl -X POST http://localhost:5000/api/quality_rules/1/execute
   ```

### 3. 查看监控结果

1. 访问Web前端页面 `web/frontend/index.html`
2. 查看数据质量分布、成功率趋势和规则执行状态
3. 查看详细的检查结果列表

## API文档

### 数据源管理API

- `GET /api/data_sources` - 获取所有数据源
- `GET /api/data_sources/<id>` - 获取单个数据源
- `POST /api/data_sources` - 创建数据源
- `PUT /api/data_sources/<id>` - 更新数据源
- `DELETE /api/data_sources/<id>` - 删除数据源
- `POST /api/data_sources/<id>/test` - 测试数据源连接
- `GET /api/data_sources/<id>/tables` - 获取数据源表列表
- `GET /api/data_sources/<id>/tables/<table_name>/columns` - 获取表列信息
- `POST /api/data_sources/<id>/refresh_tables` - 刷新数据源表列表

### 质量规则API

- `GET /api/quality_rules` - 获取所有规则
- `GET /api/quality_rules/<id>` - 获取单个规则
- `POST /api/quality_rules` - 创建规则
- `PUT /api/quality_rules/<id>` - 更新规则
- `DELETE /api/quality_rules/<id>` - 删除规则
- `POST /api/quality_rules/<id>/execute` - 执行规则
- `POST /api/quality_rules/execute_all` - 执行所有规则

### 检查结果API

- `GET /api/check_results` - 获取所有检查结果
- `GET /api/check_results/<id>` - 获取单个检查结果
- `GET /api/check_results/rule/<rule_id>` - 获取规则的检查结果
- `GET /api/check_results/summary` - 获取检查结果汇总

### 告警API

- `GET /api/alerts` - 获取所有告警
- `GET /api/alerts/<id>` - 获取单个告警
- `PUT /api/alerts/<id>/status` - 更新告警状态

## 规则引擎

### 支持的检查类型

1. **完整性检查**：验证数据是否存在缺失值
   ```json
   {
     "rule_name": "邮箱字段完整性检查",
     "data_source_id": 1,
     "data_table": "users",
     "check_type": "completeness",
     "check_column": "email",
     "expected_value": 0,  // 允许的缺失值数量
     "operator": "<="
   }
   ```

2. **准确性检查**：验证数据是否符合预期格式或范围
   ```json
   {
     "rule_name": "年龄范围检查",
     "data_source_id": 1,
     "data_table": "users",
     "check_type": "accuracy",
     "check_column": "age",
     "expected_value": "18-120",
     "operator": "within"
   }
   ```

3. **唯一性检查**：验证数据是否存在重复值
   ```json
   {
     "rule_name": "用户ID唯一性检查",
     "data_source_id": 1,
     "data_table": "users",
     "check_type": "uniqueness",
     "check_column": "user_id"
   }
   ```

4. **及时性检查**：验证数据是否在预期时间范围内更新
   ```json
   {
     "rule_name": "数据更新及时性检查",
     "data_source_id": 1,
     "data_table": "orders",
     "check_type": "timeliness",
     "check_column": "updated_at",
     "expected_value": "24h",  // 数据应在24小时内更新
     "operator": "<="
   }
   ```

5. **一致性检查**：验证数据是否符合业务规则或与其他数据源一致
   ```json
   {
     "rule_name": "订单状态一致性检查",
     "data_source_id": 1,
     "data_table": "orders",
     "check_type": "consistency",
     "check_column": "status",
     "expected_value": "pending,processing,shipped,delivered,cancelled",
     "operator": "in"
   }
   ```

## 告警系统

### 邮件告警配置

在 `config/config.ini` 中配置邮件服务器信息：

```ini
[ALERT]
ALERT_ENABLED = True
SMTP_SERVER = smtp.example.com
SMTP_PORT = 587
SMTP_USERNAME = alert@example.com
SMTP_PASSWORD = your_password
FROM_EMAIL = alert@example.com
TO_EMAILS = user1@example.com,user2@example.com
CC_EMAILS = 
```

### 告警类型

1. **实时告警**：当数据质量检查失败时立即发送
2. **每日汇总**：每天发送数据质量检查汇总报告

### 告警处理流程

1. 系统自动检测到数据质量问题
2. 生成告警记录并保存到数据库
3. 发送邮件通知相关人员
4. 相关人员查看告警并分析问题
5. 修复数据问题
6. 更新告警状态为已处理

## 开发指南

### 目录结构说明

- **config/**：存放项目配置文件
- **dags/**：Airflow任务调度文件
- **src/connectors/**：实现与各种数据源的连接
- **src/engine/**：数据质量规则引擎
- **src/managers/**：管理模块（告警、连接等）
- **src/models/**：数据模型定义
- **src/utils/**：工具函数
- **web/backend/**：Flask后端API
- **web/frontend/**：前端界面代码

### 添加新的数据质量检查器

1. 在`src/engine/quality_engine.py`中添加新的检查器类，继承`BaseChecker`
2. 实现`check()`方法
3. 在`QualityEngine`类的`check`方法中注册新的检查器

### 添加新的数据源连接器

1. 在`src/connectors/__init__.py`中添加新的连接器类，继承`BaseConnector`
2. 实现`connect()`、`disconnect()`、`execute_query()`等方法
3. 在`get_connector`函数中注册新的连接器类型

## 贡献指南

欢迎提交Issue和Pull Request！

## 许可证

MIT License
