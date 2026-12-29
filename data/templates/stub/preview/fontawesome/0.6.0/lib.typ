// Own stand-in for the one function RenderCV imports: a small drawn dot, so no Typst Universe package is needed.
#let fa-icon(name, size: 1em, ..args) = box(circle(radius: size * 0.22, fill: rgb("#555555")), baseline: -size * 0.1)
