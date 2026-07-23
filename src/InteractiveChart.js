import { createLinearScale, clamp, nearestIndex } from './scale.js';

const SVG_NS = 'http://www.w3.org/2000/svg';

function svgEl(tag, attrs = {}) {
  const el = document.createElementNS(SVG_NS, tag);
  for (const [key, value] of Object.entries(attrs)) {
    el.setAttribute(key, value);
  }
  return el;
}

function normalizeData(data) {
  return data.map((d, i) =>
    typeof d === 'object' && d !== null
      ? { label: d.label ?? String(i), value: Number(d.value) }
      : { label: String(i), value: Number(d) }
  );
}

/**
 * A dependency-free SVG chart with two direct-manipulation interactions:
 * - a playhead you drag along the x-axis to step through data points
 * - draggable points you adjust vertically to change their value in place
 */
export class InteractiveChart {
  constructor(container, options = {}) {
    this.container = typeof container === 'string' ? document.querySelector(container) : container;
    if (!this.container) throw new Error('InteractiveChart: container not found');

    this.data = normalizeData(options.data ?? []);
    this.width = options.width ?? 640;
    this.height = options.height ?? 360;
    this.margin = { top: 24, right: 24, bottom: 48, left: 48, ...(options.margin ?? {}) };
    this.valueStep = options.step ?? null;
    this.onChange = options.onChange ?? (() => {});
    this.onScrub = options.onScrub ?? (() => {});
    this.playheadIndex = 0;

    const values = this.data.map((d) => d.value);
    this.minValue = options.min ?? Math.min(...values, 0);
    this.maxValue = options.max ?? Math.max(...values, 1);
    if (this.minValue === this.maxValue) this.maxValue += 1;

    this._buildScales();
    this._render();
    this._setPlayheadToIndex(0, { silent: true });
  }

  _buildScales() {
    const plotWidth = this.width - this.margin.left - this.margin.right;
    const plotHeight = this.height - this.margin.top - this.margin.bottom;
    this.plotWidth = plotWidth;
    this.plotHeight = plotHeight;
    this.xScale = createLinearScale([0, Math.max(this.data.length - 1, 1)], [0, plotWidth]);
    this.yScale = createLinearScale([this.minValue, this.maxValue], [plotHeight, 0]);
  }

  _render() {
    this.svg = svgEl('svg', {
      viewBox: `0 0 ${this.width} ${this.height}`,
      width: '100%',
      height: this.height,
      class: 'interactive-chart',
      role: 'img',
      'aria-label': 'Interactive data chart',
    });

    this.plot = svgEl('g', { transform: `translate(${this.margin.left},${this.margin.top})` });
    this.svg.appendChild(this.plot);

    this.gridGroup = svgEl('g', { class: 'ic-grid' });
    this.axisGroup = svgEl('g', { class: 'ic-axis' });
    this.lineGroup = svgEl('g', { class: 'ic-line' });
    this.pointsGroup = svgEl('g', { class: 'ic-points' });
    this.playheadGroup = svgEl('g', { class: 'ic-playhead' });
    this.readout = svgEl('text', { class: 'ic-readout', x: 0, y: -8, 'font-size': 13 });

    this.plot.append(
      this.gridGroup,
      this.axisGroup,
      this.lineGroup,
      this.pointsGroup,
      this.playheadGroup,
      this.readout
    );

    this._renderGrid();
    this._renderAxis();
    this._renderLine();
    this._renderPoints();
    this._renderPlayhead();

    this.container.innerHTML = '';
    this.container.appendChild(this.svg);
  }

  _renderGrid() {
    this.gridGroup.innerHTML = '';
    const ticks = 4;
    for (let i = 0; i <= ticks; i++) {
      const value = this.minValue + ((this.maxValue - this.minValue) * i) / ticks;
      const y = this.yScale(value);
      this.gridGroup.appendChild(
        svgEl('line', { x1: 0, x2: this.plotWidth, y1: y, y2: y, class: 'ic-gridline' })
      );
      this.gridGroup.appendChild(
        svgEl('text', { x: -8, y: y + 4, class: 'ic-tick', 'text-anchor': 'end' })
      ).textContent = value.toFixed(1);
    }
  }

  _renderAxis() {
    this.axisGroup.innerHTML = '';
    this.axisGroup.appendChild(
      svgEl('line', { x1: 0, x2: this.plotWidth, y1: this.plotHeight, y2: this.plotHeight, class: 'ic-axis-line' })
    );
    this.data.forEach((d, i) => {
      const x = this.xScale(i);
      const label = svgEl('text', {
        x,
        y: this.plotHeight + 20,
        class: 'ic-tick',
        'text-anchor': 'middle',
      });
      label.textContent = d.label;
      this.axisGroup.appendChild(label);
    });
  }

  _renderLine() {
    this.lineGroup.innerHTML = '';
    this.linePath = svgEl('path', { class: 'ic-line-path', fill: 'none' });
    this.lineGroup.appendChild(this.linePath);
    this._updateLinePath();
  }

  _updateLinePath() {
    const d = this.data
      .map((point, i) => `${i === 0 ? 'M' : 'L'} ${this.xScale(i)} ${this.yScale(point.value)}`)
      .join(' ');
    this.linePath.setAttribute('d', d);
  }

  _renderPoints() {
    this.pointsGroup.innerHTML = '';
    this.pointEls = this.data.map((point, i) => {
      const circle = svgEl('circle', {
        cx: this.xScale(i),
        cy: this.yScale(point.value),
        r: 6,
        class: 'ic-point',
        tabindex: 0,
        role: 'slider',
        'aria-valuenow': point.value,
        'aria-label': `${point.label} value`,
      });
      circle.addEventListener('pointerdown', (e) => this._startPointDrag(e, i));
      circle.addEventListener('keydown', (e) => this._handlePointKeydown(e, i));
      this.pointsGroup.appendChild(circle);
      return circle;
    });
  }

  _renderPlayhead() {
    this.playheadGroup.innerHTML = '';
    this.playheadLine = svgEl('line', {
      x1: 0,
      x2: 0,
      y1: 0,
      y2: this.plotHeight,
      class: 'ic-playhead-line',
    });
    this.playheadHandle = svgEl('circle', {
      cx: 0,
      cy: this.plotHeight + 8,
      r: 8,
      class: 'ic-playhead-handle',
      tabindex: 0,
      role: 'slider',
      'aria-label': 'Playhead scrubber',
    });
    this.playheadHandle.addEventListener('pointerdown', (e) => this._startScrub(e));
    this.playheadHandle.addEventListener('keydown', (e) => this._handleScrubKeydown(e));
    this.playheadGroup.append(this.playheadLine, this.playheadHandle);
  }

  _plotPointerX(evt) {
    const rect = this.svg.getBoundingClientRect();
    const scaleX = this.width / rect.width;
    const svgX = (evt.clientX - rect.left) * scaleX;
    return svgX - this.margin.left;
  }

  _plotPointerY(evt) {
    const rect = this.svg.getBoundingClientRect();
    const scaleY = this.height / rect.height;
    const svgY = (evt.clientY - rect.top) * scaleY;
    return svgY - this.margin.top;
  }

  // --- Playhead scrubbing: move through the data by dragging along the x-axis ---

  _startScrub(evt) {
    evt.preventDefault();
    this.playheadHandle.setPointerCapture(evt.pointerId);
    const move = (e) => this._scrubTo(this._plotPointerX(e));
    const up = () => {
      window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerup', up);
    };
    window.addEventListener('pointermove', move);
    window.addEventListener('pointerup', up);
    this._scrubTo(this._plotPointerX(evt));
  }

  _scrubTo(plotX) {
    const clampedX = clamp(plotX, 0, this.plotWidth);
    const targetIndex = this.xScale.invert(clampedX);
    const xs = this.data.map((_, i) => this.xScale(i));
    const nearest = nearestIndex(xs, clampedX);
    this._setPlayheadToIndex(nearest);
  }

  _handleScrubKeydown(evt) {
    if (evt.key === 'ArrowLeft') {
      evt.preventDefault();
      this._setPlayheadToIndex(clamp(this.playheadIndex - 1, 0, this.data.length - 1));
    } else if (evt.key === 'ArrowRight') {
      evt.preventDefault();
      this._setPlayheadToIndex(clamp(this.playheadIndex + 1, 0, this.data.length - 1));
    }
  }

  _setPlayheadToIndex(index, { silent = false } = {}) {
    this.playheadIndex = index;
    const x = this.xScale(index);
    this.playheadLine.setAttribute('x1', x);
    this.playheadLine.setAttribute('x2', x);
    this.playheadHandle.setAttribute('cx', x);

    this.pointEls.forEach((el, i) => el.classList.toggle('ic-point-active', i === index));

    const point = this.data[index];
    this.readout.textContent = `${point.label}: ${point.value.toFixed(2)}`;

    if (!silent) this.onScrub(index, point.value, this.data);
  }

  // --- Point dragging: adjust a value directly on the visualization ---

  _startPointDrag(evt, index) {
    evt.preventDefault();
    evt.stopPropagation();
    const circle = this.pointEls[index];
    circle.setPointerCapture(evt.pointerId);
    this._setPlayheadToIndex(index);

    const move = (e) => this._dragPointTo(index, this._plotPointerY(e));
    const up = () => {
      window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerup', up);
    };
    window.addEventListener('pointermove', move);
    window.addEventListener('pointerup', up);
  }

  _dragPointTo(index, plotY) {
    const clampedY = clamp(plotY, 0, this.plotHeight);
    let value = this.yScale.invert(clampedY);
    if (this.valueStep) value = Math.round(value / this.valueStep) * this.valueStep;
    value = clamp(value, this.minValue, this.maxValue);
    this.setValue(index, value);
  }

  _handlePointKeydown(evt, index) {
    const step = this.valueStep ?? (this.maxValue - this.minValue) / 100;
    if (evt.key === 'ArrowUp') {
      evt.preventDefault();
      this.setValue(index, clamp(this.data[index].value + step, this.minValue, this.maxValue));
    } else if (evt.key === 'ArrowDown') {
      evt.preventDefault();
      this.setValue(index, clamp(this.data[index].value - step, this.minValue, this.maxValue));
    }
  }

  // --- Public API ---

  setValue(index, value) {
    this.data[index].value = value;
    const circle = this.pointEls[index];
    circle.setAttribute('cy', this.yScale(value));
    circle.setAttribute('aria-valuenow', value);
    this._updateLinePath();
    if (index === this.playheadIndex) {
      this.readout.textContent = `${this.data[index].label}: ${value.toFixed(2)}`;
    }
    this.onChange(index, value, this.data);
  }

  setPlayheadIndex(index) {
    this._setPlayheadToIndex(clamp(index, 0, this.data.length - 1));
  }

  getData() {
    return this.data.map((d) => ({ ...d }));
  }

  destroy() {
    this.container.innerHTML = '';
  }
}
