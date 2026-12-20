declare namespace LabLattice {
  /** Mount the color picker into an element. */
  const ColorPicker: { mount(element: HTMLElement): void };
  const color: {
    /** sRGB 0-255 to CIELAB D50 [L, a, b]. */
    rgb2lab(r: number, g: number, b: number): [number, number, number];
    /** CIELAB D50 to sRGB 0-255, clamped to the gamut. */
    lab2rgb(L: number, a: number, b: number): [number, number, number];
    hsv2rgb(h: number, s: number, v: number): [number, number, number];
    rgb2hsv(r: number, g: number, b: number): [number, number, number];
    inGamut(L: number, a: number, b: number): boolean;
    /** Largest chroma sRGB holds at lightness L and hue angle h (radians). */
    gamutMaxChroma(L: number, h: number): number;
    /** Snap a Lab color; ramp limits L to 5, 15 ... 95. */
    lattice(lab: [number, number, number], ramp?: boolean): { snap: { L: number; a: number; b: number }; scale: { L: number; a: number; b: number }[] };
    /** Every lattice point inside sRGB as [L, a, b]. */
    latticePoints: [number, number, number][];
  };
  /** Highlight source as HTML (lines of spans). lang is "python" (default) or "plain". */
  function highlight(code: string, lang?: "python" | "plain"): string;
  const CodeBlock: {
    render(code: string, opts?: { lang?: "python" | "plain"; lineNumbers?: boolean; start?: number }): string;
    mount(element: HTMLElement, code: string, opts?: { lang?: "python" | "plain"; lineNumbers?: boolean; start?: number }): void;
  };
}
