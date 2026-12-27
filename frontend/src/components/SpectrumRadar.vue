<template>
  <div class="radar-wrap">
    <svg ref="svgEl" :viewBox="`0 0 ${size} ${size}`" class="radar-svg"></svg>
  </div>
</template>

<script setup>
import { onMounted, ref, watch } from 'vue'
import * as d3 from 'd3'
import { gsap } from 'gsap'

const props = defineProps({
  items: {
    type: Array,
    default: () => []
  },
  size: {
    type: Number,
    default: 320
  },
  accentColor: {
    type: String,
    default: '#ff5a36'
  }
})

const svgEl = ref(null)

function renderChart() {
  if (!svgEl.value || !props.items.length) return

  const svg = d3.select(svgEl.value)
  svg.selectAll('*').remove()

  const s = props.size
  const cx = s / 2
  const cy = s / 2
  const radius = s * 0.34
  const levels = 4
  const total = props.items.length
  const angleSlice = (Math.PI * 2) / total

  const g = svg.append('g').attr('transform', `translate(${cx}, ${cy})`)

  // Concentric grid polygons
  for (let lvl = 1; lvl <= levels; lvl++) {
    const r = (radius / levels) * lvl
    const pts = props.items.map((_, i) => {
      const a = angleSlice * i - Math.PI / 2
      return [r * Math.cos(a), r * Math.sin(a)]
    })
    g.append('polygon')
      .attr('points', pts.map(p => p.join(',')).join(' '))
      .attr('fill', lvl % 2 === 0 ? 'rgba(15,23,42,0.02)' : 'none')
      .attr('stroke', 'rgba(15,23,42,0.12)')
      .attr('stroke-width', 1)
  }

  // Axis lines & labels
  props.items.forEach((item, i) => {
    const a = angleSlice * i - Math.PI / 2
    const x2 = radius * Math.cos(a)
    const y2 = radius * Math.sin(a)

    g.append('line')
      .attr('x1', 0)
      .attr('y1', 0)
      .attr('x2', x2)
      .attr('y2', y2)
      .attr('stroke', 'rgba(15,23,42,0.12)')
      .attr('stroke-width', 1)

    const lx = (radius + 24) * Math.cos(a)
    const ly = (radius + 24) * Math.sin(a)
    const anchor = Math.abs(Math.cos(a)) < 0.2 ? 'middle' : Math.cos(a) > 0 ? 'start' : 'end'

    g.append('text')
      .attr('x', lx)
      .attr('y', ly)
      .attr('dy', '0.35em')
      .attr('text-anchor', anchor)
      .attr('font-size', '10px')
      .attr('font-weight', '600')
      .attr('fill', '#334155')
      .text(`${item.label} (${item.score})`)
  })

  // Data polygon
  const dataPts = props.items.map((item, i) => {
    const val = Math.max(0, Math.min(100, Number(item.score) || 0)) / 100
    const a = angleSlice * i - Math.PI / 2
    return [radius * val * Math.cos(a), radius * val * Math.sin(a)]
  })

  const poly = g.append('polygon')
    .attr('points', dataPts.map(p => p.join(',')).join(' '))
    .attr('fill', props.accentColor)
    .attr('fill-opacity', 0.18)
    .attr('stroke', props.accentColor)
    .attr('stroke-width', 2.2)

  // Data dots
  g.selectAll('.radar-dot')
    .data(dataPts)
    .enter()
    .append('circle')
    .attr('class', 'radar-dot')
    .attr('cx', d => d[0])
    .attr('cy', d => d[1])
    .attr('r', 3.5)
    .attr('fill', props.accentColor)
    .attr('stroke', '#ffffff')
    .attr('stroke-width', 1.5)

  const mm = gsap.matchMedia()
  mm.add('(prefers-reduced-motion: no-preference)', () => {
    gsap.from(poly.node(), {
      scale: 0.3,
      autoAlpha: 0,
      transformOrigin: '50% 50%',
      duration: 0.65,
      ease: 'power3.out'
    })
  })
}

onMounted(renderChart)
watch(() => props.items, renderChart, { deep: true })
</script>

<style scoped>
.radar-wrap {
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
}

.radar-svg {
  width: 100%;
  max-width: 340px;
  height: auto;
  overflow: visible;
}
</style>
