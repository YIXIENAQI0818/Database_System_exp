# Database System Experiments

> 数据库系统概论课程实验 — 2025 秋 · 第五学期 · 程宣赫 (2023202250)

## 目录结构

```
Database_System_exp/
├── 实验一/                        # 基于文件系统的商城库存管理系统
│   ├── Inven.cpp                  #   C++ 库存管理程序
│   ├── products.csv / records.csv #   数据文件
│   └── 实验报告.docx
│
├── 实验二/                        # DBMS 安装及数据定义
│   ├── 实验截图/                   #   操作截图 (10 张)
│   ├── 实验数据/tbl/               #   TPC-H 原始数据表
│   └── 实验报告二.docx
│
├── 实验三/                        # SQL 查询
│   ├── 实验三 SQL-查询.docx        #   查询题目
│   └── 实验报告三.docx
│
├── 实验四/                        # 数据库安全性与完整性
│   ├── 实验四 数据库安全性与完整性.docx
│   └── 实验报告四.docx
│
├── 实验五/                        # 全栈数据管理系统
│   ├── 程宣赫+2023202250+实验五/
│   │   ├── project/
│   │   │   ├── app/               #   FastAPI 后端
│   │   │   ├── frontend/          #   Vue 前端
│   │   │   └── database/          #   数据库脚本
│   │   └── 实验报告.docx
│   ├── *.csv                      #   数据集 (employment/financial/region)
│   └── 汇报PPT.pptx
│
├── 实验六/                        # 查询性能调优
│   ├── TPC-H Tool/                #   TPC-H 基准测试工具
│   ├── queries/                   #   22 条 TPC-H 查询 SQL
│   ├── 实验六 实验讲解.pptx
│   └── 实验六 实验说明.docx
│
└── README.md
```

## 实验概览

| 实验 | 主题 | 技术栈 | 核心内容 |
|------|------|--------|---------|
| 1 | 文件系统库存管理 | C++ | 文件 I/O、CRUD 操作、CSV 解析 |
| 2 | DBMS 安装与数据定义 | PostgreSQL / MySQL | 安装配置、DDL、数据导入、TPC-H |
| 3 | SQL 查询 | SQL | 复杂查询、聚合、子查询、JOIN |
| 4 | 安全性与完整性 | SQL | 权限管理、约束、触发器、事务 |
| 5 | 全栈数据管理系统 | FastAPI + Vue + SQL | RESTful API、前后端分离、数据可视化 |
| 6 | 查询性能调优 | PostgreSQL / TPC-H | 索引优化、EXPLAIN ANALYZE、TPC-H 22 条查询 |

## 实验五项目结构

```
实验五/project/
├── app/                   # FastAPI 后端
│   ├── main.py            #   应用入口
│   ├── crud.py            #   CRUD 操作
│   ├── models.py          #   SQLAlchemy 模型
│   ├── schemas.py         #   Pydantic 数据校验
│   ├── database.py        #   数据库连接
│   └── api/               #   RESTful 路由
│       ├── users.py / data.py / reports.py
├── frontend/              # Vue 3 前端
│   └── src/
│       ├── components/ / views/ / router/
└── database/              # SQL 脚本
```

## 实验六 TPC-H 查询

22 条标准 TPC-H 查询 SQL，涵盖：扫描/聚合/连接/子查询/EXISTS/窗口函数等，用于数据库查询性能基准测试与调优。

## License

Educational purpose — Database System coursework.
