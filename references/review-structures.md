# Analytical Framework Reference

## Gap Logic Chain

The core analytical framework for paper reviews. Every review should trace this chain:

```
Existing Methods (§2)     → Prior Attempts (§3)     → Remaining Problems (§4)     → This Paper's Solution (§5)
     ↓                           ↓                           ↓                            ↓
 What limitations exist?   How have others tried      What new problems did        How does this paper
                           to address them?           those attempts create?        address the gap?
```

### Example: UAV VLN Paper

1. **现有方法不足**: Ground VLN uses discrete actions, can't capture 6DoF flight dynamics
2. **已有研究尝试**: AerialVLN/CityNav extended to aerial, but still discrete 4DoF
3. **引入新问题**: Discrete→continuous gap, data scarcity, long-range search needs assistance
4. **本文方法**: OpenUAV platform + 6DoF dataset + UAV-Need-Help benchmark + MLLM navigator

## 8-Part Structure

| Section | Focus | Gap Role |
|---------|-------|----------|
| §1 核心任务 | Problem statement + significance | Context |
| §2 现有方法与不足 | Existing approaches + specific limitations | Gap Part 1 |
| §3 已有研究如何解决 | Prior attempts to address limitations | Gap Part 2 |
| §4 又引入什么问题 | New problems from prior attempts | Gap Part 3 → Motivation |
| §5 本文方法 | Core methodology | Solution |
| §6 实现路径 | Implementation details | Technical depth |
| §7 实验设置 | Setup, baselines, metrics | Evaluation context |
| §8 实验结果 | Results, ablations, analysis, summary | Evidence |

## Writing Guidelines

### Density
- Target 12 pages, high information density
- Continuous prose, not bullet-point dumps
- Every sentence should carry information

### Figures
- Use individually extracted images (`assets/images/`)
- Full page renders ONLY for tables
- Filter out images < 100px (icons/logos)
- Use subfigures for multi-panel figures

### Key Insights
- Use `\begin{keybox}...\end{keybox}` for:
  - Core research questions
  - Gap logic chain links
  - Technical contribution summaries
  - Key findings

### Language
- Chinese by default
- English technical terms inline (no translation for well-known terms)
- Mathematical notation in standard LaTeX

## Common Pitfalls

1. **Shallow coverage**: Don't skip appendix, ablations, discussion
2. **No gap chain**: Sections 2→3→4→5 must form a logical chain
3. **Full page figures**: Use extracted images, not page renders
4. **Generic naming**: Always `精读报告_Title_ArxivID.pdf`
5. **Single pass LaTeX**: Run xelatex twice for cross-references
