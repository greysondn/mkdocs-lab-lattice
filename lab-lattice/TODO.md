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

The light variant is built (see "Light variant" in `docs/design-system.md`) and works, but is not tuned. Still to do, if the owner wants it:

- Measure contrast on the light variant. The ratios in the docs are all dark-variant numbers.
- Soften the loud colors, the cyan `greysondn` box first. The owner expects functional, not pretty, so this is optional.
- Check the color picker and the Kenney assets on a light page. Only the tokens and the components in `demo.html` were checked.
