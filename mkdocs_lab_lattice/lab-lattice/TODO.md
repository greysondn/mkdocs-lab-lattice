# Lab Lattice to-do

Things the system doesn't settle yet. Nothing here is a rule.

## Progress bar

Lab Lattice has no progress bar component, and the owner hasn't decided what one should look like. Until they do, a project needing one can use the proposal below or something of its own.

### Proposal

**Not a standard.** Built for one project from existing tokens, so that it follows the system's rules on color and corners. It isn't in `components/bundle.css`.

The bar is a box one surface level up from whatever it sits in, shown here inside a level 2 box. Its fill uses a role's accent color, and it has no motion.

```html
<div class="progress" role="progressbar" aria-valuenow="40">
    <div class="progress-fill" style="width: 40%"></div>
</div>
```

```css
.progress {
    overflow: hidden;
    height: var(--space-1);
    background: var(--surface-3);
    border: 1px solid var(--outline-3);
    border-radius: var(--radius-1);
}

.progress-fill {
    width: 0;
    height: 100%;
    background: var(--info-accent);
}

.progress-success .progress-fill {
    background: var(--success-accent);
}

.progress-warning .progress-fill {
    background: var(--warning-accent);
}

.progress-danger .progress-fill {
    background: var(--danger-accent);
}
```

The roles as used so far: info while running, success when finished, warning when cancelled, danger when failed.

### Still to decide

- Whether the look is right, and whether it joins `components/bundle.css`.
- How to show progress when the total isn't known. The system has no motion by default, so an animated bar isn't a given.
- Whether the surface level should follow the box the bar sits in, instead of being fixed.

## Light variant

Lab Lattice is dark only. The owner wants a light variant, for the documentation theme (see `documentation/CLAUDE.md`). The approach they chose: the same colors, with the lightness ramp inverted. It is not designed or built yet.

The system was never made for a light theme, so the owner expects it to be functional, not pretty. Do not add light tokens until the owner asks for the work.
