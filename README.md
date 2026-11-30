# 文物修复协作台

文保单位、修复师和文物主管协同登记文物信息、评估病害程度、制定修复方案、跟踪修复实施并管理修复材料与影像档案。

这是一个前后端分离的管理平台：前端 Vue 3 + Vite + TypeScript，后端 FastAPI（Python）。
两边各自独立启动，前端 dev server 已关掉自动打开页面，启动后按终端打印的地址手工打开。

## 目录结构

```text
.
├── frontend/                 Vue 3 + Vite + TypeScript 前端
│   ├── src/views/WorkbenchView.vue|tsx  全部模块共享工作台
│   ├── src/data/modules.ts              21个业务模块配置
│   ├── src/api/              统一请求封装
│   └── vite.config.ts        dev server 配置（open: false）
├── backend/                  FastAPI（Python） 后端
│   ├── app/routers/resource.py  通用查询/导出/登记/动作接口
│   ├── app/services/<key>.py    每个模块独立领域逻辑
│   ├── app/services/base.py     共享服务骨架
│   └── app/store.py          内存数据仓库与示例数据
├── .gitignore
└── docker-compose.yml
```

## 启动

### 后端

```bash
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./run.sh
```

健康检查：`curl http://127.0.0.1:8000/api/health`

### 前端

```bash
cd frontend
npm ci
npm run dev
```

前端默认监听 `http://127.0.0.1:5173/`，dev server 不会自动打开浏览器，
需要自己访问。`/api` 由 vite 代理到后端 `http://127.0.0.1:8000`。

## 业务模块

| 模块 | 目录 | 业务对象 | 主要字段 |
| --- | --- | --- | --- |
| 文物登记 | `relic_registry` | 文物 | 文物名称、年代、材质 |
| 病害评估 | `condition_eval` | 评估单 | 文物名称、病害类型、受损程度 |
| 修复方案 | `restoration_plan` | 方案 | 方案编号、文物名称、修复目标 |
| 修复实施 | `treatment` | 实施记录 | 修复部位、处理工艺、使用材料 |
| 材料管理 | `material` | 材料 | 材料名称、规格型号、供应商 |
| 环境监测 | `environment` | 监测记录 | 监测区域、温度、湿度 |
| 展出管理 | `exhibition` | 展品 | 展品名称、展出地点、起止日期 |
| 保险登记 | `insurance` | 保险单 | 保险单号、承保文物、保额 |
| 运输记录 | `transportation` | 运输单 | 运输编号、文物名称、起运地点 |
| 影像采集 | `photogrammetry` | 采集记录 | 采集对象、采集方式、分辨率 |
| 研究记录 | `research` | 研究课题 | 研究课题、研究文物、研究人员 |
| 借展管理 | `loan_manage` | 借展单 | 借展单位、借展文物、借展期限 |
| 专家会审 | `expert_review` | 会审记录 | 会审主题、参与专家、会审日期 |
| 档案归档 | `archive_doc` | 档案 | 档案编号、档案类型、关联文物 |
| 缺件重核清单 | `missing_recheck` | 重核单 | 采集对象、缺失视角、缺件类别 |
| 捐赠记录 | `donation` | 捐赠单 | 捐赠方、捐赠文物、评估价值 |
| 实训管理 | `internship` | 实训记录 | 实训主题、实训对象、指导教师 |
| 宣传教育 | `outreach` | 活动 | 活动主题、受众群体、活动形式 |
| 法规追踪 | `legal` | 法规 | 法规名称、发布机构、生效日期 |
| 资金管理 | `funding` | 资金单 | 资金编号、资金来源、拨付金额 |
| 风险防控 | `risk_control` | 防控记录 | 防控对象、风险类型、风险等级 |

## 约定

- 全部模块共享 `frontend/src/views/WorkbenchView.vue` 和一套资源路由。
- 后端各业务模块位于 `backend/app/services/`，业务字段及动作由各服务声明。
- 列表接口统一返回 `{ items, total, page, size }`，动作接口统一返回 `{ ok, message }`。
- 状态流转只允许在 `app/services` 里改，路由层不做业务判断。
