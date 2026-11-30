<template>
  <div class="app-shell">
    <aside class="app-side">
      <h1 class="app-title">文物修复协作台</h1>
      <nav class="nav-list">
        <RouterLink v-for="item in navItems" :key="item.path" :to="item.path" class="nav-item">
          {{ item.label }}
        </RouterLink>
      </nav>
    </aside>
    <main class="app-main">
      <header class="app-head">
        <span class="head-desc">文保单位、修复师和文物主管协同登记文物信息、评估病害程度、制定修复方案、跟踪修复实施并管理修复材料与影像档案。</span>
        <span class="head-user">当前值班：应用开发组</span>
      </header>
      <RouterView />
    </main>
  </div>
</template>

<script setup lang="ts">
const navItems = [{ label: "运营概览", path: "/" }, { label: "文物登记", path: "/relic_registry" }, { label: "病害评估", path: "/condition_eval" }, { label: "修复方案", path: "/restoration_plan" }, { label: "修复实施", path: "/treatment" }, { label: "材料管理", path: "/material" }, { label: "环境监测", path: "/environment" }, { label: "展出管理", path: "/exhibition" }, { label: "保险登记", path: "/insurance" }, { label: "运输记录", path: "/transportation" }, { label: "影像采集", path: "/photogrammetry" }, { label: "研究记录", path: "/research" }, { label: "借展管理", path: "/loan_manage" }, { label: "专家会审", path: "/expert_review" }, { label: "档案归档", path: "/archive_doc" }, { label: "缺件重核", path: "/missing_recheck" }, { label: "捐赠记录", path: "/donation" }, { label: "实训管理", path: "/internship" }, { label: "宣传教育", path: "/outreach" }, { label: "法规追踪", path: "/legal" }, { label: "资金管理", path: "/funding" }, { label: "风险防控", path: "/risk_control" }]
</script>
