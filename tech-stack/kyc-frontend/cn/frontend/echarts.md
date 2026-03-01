# ECharts

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | [echarts.apache.org](https://echarts.apache.org) |
| 官方文档 | [echarts.apache.org/handbook](https://echarts.apache.org/handbook/en/get-started/) |
| GitHub | [apache/echarts](https://github.com/apache/echarts) |
| 项目中的版本 | ^5.4.3 |
| 所属层级 | 前端 |
| 许可证 | Apache-2.0 |

## 是什么？

ECharts 是 Apache 基金会旗下的开源数据可视化库，为 KYC 合规平台提供仪表盘图表和数据分析视图。项目通过 `echarts-for-react`（^3.0.2）封装组件与 React 集成，实现声明式的图表渲染。其核心特性包括：

- **Option 驱动**：通过 JSON 配置对象描述图表，数据与样式完全分离
- **图表类型丰富**：涵盖折线图、柱状图、饼图、仪表盘等 20+ 种图表类型
- **交互与动画**：内置 tooltip、legend 联动、数据缩放等开箱即用的交互能力

## 为什么选它？

- **配置式 API 降低门槛**：相比 D3 需要手写 SVG 和数据绑定逻辑，ECharts 通过 option 对象即可生成复杂图表，开发效率更高
- **大数据量渲染能力**：基于 Canvas/WebGL 的底层渲染引擎，高效处理 KYC 平台中上万条案件统计数据的图表展示
- **echarts-for-react 封装成熟**：提供 `<ReactECharts>` 组件，自动处理实例生命周期和响应式更新，与 React 开发模式无缝衔接

### 与备选方案对比

| 维度 | ECharts | Chart.js | D3 |
|------|---------|----------|----|
| 配置复杂度 | Option 对象，低 | 配置式，低 | 命令式，高 |
| 图表种类 | 20+ 种 | 8 种基础 | 无限（自定义） |
| 大数据性能 | Canvas/WebGL | Canvas | SVG（需优化） |
| 定制自由度 | 中等 | 低 | 极高 |

> 项目采用 ECharts + D3 组合策略：ECharts 负责 Dashboard 标准统计图表（快速交付），D3 负责 CaseChart 组织架构图（高度定制）。

## 在项目中怎么用的？

### 使用场景 1：Dashboard 案件统计图表

Dashboard 组件中使用 ECharts 展示案件处理统计数据，包括按状态分布的饼图、按时间趋势的折线图和按类型分类的柱状图：

```tsx
import ReactECharts from 'echarts-for-react'

const CaseStatisticsChart = ({ data }: Props) => {
  const option: EChartsOption = {
    tooltip: { trigger: 'axis' },
    legend: { data: ['New Cases', 'Completed', 'Pending Review'] },
    xAxis: { type: 'category', data: data.dates },
    yAxis: { type: 'value' },
    series: [
      { name: 'New Cases', type: 'line', data: data.newCases },
      { name: 'Completed', type: 'bar', data: data.completed },
      { name: 'Pending Review', type: 'line', data: data.pending }
    ]
  }

  return <ReactECharts option={option} style={{ height: 400 }} />
}
```

`echarts-for-react` 的 `<ReactECharts>` 组件接收 `option` prop，当数据变化时自动调用 `echartsInstance.setOption()` 进行增量更新，无需手动管理图表实例。

### 使用场景 2：监控告警图表

持续监控（Ongoing Monitoring）模块使用 ECharts 展示告警趋势和风险评分变化，帮助合规人员快速识别高风险案件的异常波动。图表配置中通过 `visualMap` 实现风险等级的颜色映射，红色表示高风险区间，黄色表示中等风险。

### 使用场景 3：响应式尺寸适配

项目使用 `react-virtualized-auto-sizer` 配合 ECharts 实现图表容器的自适应尺寸：

```tsx
import AutoSizer from 'react-virtualized-auto-sizer'

const ResponsiveChart = ({ option }: Props) => (
  <AutoSizer>
    {({ width, height }) => (
      <ReactECharts
        option={option}
        style={{ width, height }}
        opts={{ renderer: 'canvas' }}
      />
    )}
  </AutoSizer>
)
```

`AutoSizer` 监听父容器尺寸变化并传递最新的 `width`/`height`，ECharts 据此自动调整图表布局，确保在不同屏幕尺寸和侧边栏折叠/展开状态下均能正确显示。

## 关键概念

### 概念 1：Option 配置驱动

ECharts 的核心设计理念是"option 即图表"。一个完整的 option 对象包含 `title`、`tooltip`、`legend`、`xAxis`、`yAxis`、`series` 等配置项，描述了图表的全部外观和行为。项目中将 option 的构造逻辑封装在独立函数中，使图表配置与 UI 组件解耦，便于复用和测试。

### 概念 2：echarts-for-react 生命周期

`echarts-for-react` 封装了 ECharts 实例的完整生命周期：组件挂载时创建实例，props 变化时调用 `setOption` 更新，组件卸载时调用 `dispose` 释放资源。通过 `onChartReady` 回调可获取原生实例，用于手动触发数据缩放等高级场景。

### 概念 3：响应式尺寸与 Auto Sizer

配合 `react-virtualized-auto-sizer` 监听父容器尺寸变化，将最新的 `width`/`height` 传递给 ECharts，确保图表在侧边栏折叠/展开、窗口缩放等场景下自适应显示。

### 概念 4：MUI 主题集成

通过读取 MUI `theme.palette` 值构造 ECharts 的 `color` 数组，确保图表配色与平台视觉风格统一。品牌主题切换时图表配色随之变更。

## 踩坑与经验

- **按需引入减小包体积**：ECharts 完整包体积约 1MB。项目通过 `import * as echarts from 'echarts/core'` 配合按需注册图表类型（`BarChart`、`LineChart` 等）和组件（`TooltipComponent`、`LegendComponent` 等），有效减小最终打包体积约 40%
  - 解决方案：在统一的 `echarts-setup.ts` 中集中注册所需模块，避免各组件重复引入

- **图表容器高度为 0 导致不渲染**：ECharts 需要容器有明确的宽高才能正确渲染。当图表位于动态显示的面板（如折叠区域）中时，容器初始高度可能为 0
  - 解决方案：使用 `react-virtualized-auto-sizer` 确保容器尺寸可用后再渲染图表，或在面板展开动画结束后调用 `echartsInstance.resize()`

- **深色/浅色主题切换后图表未更新**：MUI 主题变更不会自动触发 ECharts 重新渲染
  - 解决方案：监听主题变化，重新构造 option 中的 `color` 数组并传递给 `<ReactECharts>`，利用其自动 diff 机制更新图表

## 延伸学习

- [ECharts 官方示例集](https://echarts.apache.org/examples/en/) -- 丰富的交互式图表示例
- [ECharts 配置项手册](https://echarts.apache.org/en/option.html) -- 完整的 option API 参考
- [echarts-for-react GitHub](https://github.com/hustcc/echarts-for-react) -- React 封装库文档
- [ECharts 按需引入指南](https://echarts.apache.org/handbook/en/basics/import/) -- 优化包体积的官方指引

## 关联技术

- [→ D3](d3.md) -- 项目中另一个可视化库，用于组织架构图等自定义场景
- [→ React](react.md) -- 通过 echarts-for-react 与 React 组件模型集成
- [→ MUI](mui.md) -- 图表配色与 MUI 主题系统保持一致
- [→ Vite](../devops/vite.md) -- 构建工具，通过 manualChunks 将 ECharts 拆分为独立 vendor chunk
