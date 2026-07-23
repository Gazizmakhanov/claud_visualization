# interactive-viz

A dependency-free SVG chart library for directly manipulating data:

- **Scrub through the data** — drag the playhead handle under the chart along the x-axis to move from one data point to the next (or use arrow keys).
- **Adjust values on the chart** — drag any point vertically to change its value in place; the line and the value readout update live.

No build step or framework required — it's a plain ES module you can import directly in the browser or bundle with any tool.

## Usage

```html
<div id="chart"></div>
<link rel="stylesheet" href="node_modules/interactive-viz/src/style.css" />
<script type="module">
  import { InteractiveChart } from 'interactive-viz';

  const chart = new InteractiveChart('#chart', {
    data: [
      { label: 'Mon', value: 12 },
      { label: 'Tue', value: 19 },
      { label: 'Wed', value: 8 },
    ],
    width: 640,
    height: 320,
    min: 0,
    max: 30,
    onScrub: (index, value) => console.log('scrubbed to', index, value),
    onChange: (index, value) => console.log('point changed', index, value),
  });
</script>
```

`data` can also be a plain array of numbers (`[12, 19, 8]`), in which case labels default to the index.

### Options

| Option     | Default                                       | Description                                          |
| ---------- | ---------------------------------------------- | ----------------------------------------------------- |
| `data`     | `[]`                                            | Array of numbers or `{ label, value }` objects        |
| `width`    | `640`                                           | SVG viewBox width                                     |
| `height`   | `360`                                           | SVG viewBox height                                    |
| `margin`   | `{ top: 24, right: 24, bottom: 48, left: 48 }`   | Plot margins                                          |
| `min`/`max`| derived from data                               | Value domain; also the drag clamp range               |
| `step`     | `null` (continuous)                             | Snap increment when dragging/adjusting a point's value |
| `onScrub`  | `() => {}`                                      | Called with `(index, value, data)` when the playhead moves |
| `onChange` | `() => {}`                                      | Called with `(index, value, data)` when a point's value changes |

### API

- `chart.setValue(index, value)` — set a point's value programmatically
- `chart.setPlayheadIndex(index)` — move the playhead programmatically
- `chart.getData()` — returns a copy of the current data
- `chart.destroy()` — removes the chart from its container

## Demo

Open `demo/index.html` with any static file server (it uses ES module imports, so it must be served over `http://`, not opened via `file://`):

```
npx serve demo
```

## Development

```
npm test
```

Pure scale/math helpers (`createLinearScale`, `clamp`, `nearestIndex`) are unit tested in `test/scale.test.js`. Drag interactions are exercised via the live demo since they depend on pointer events and layout.
