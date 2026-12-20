# Example site

This page is the default kind, an ordinary documentation page.

```python title="example.py"
class Board:
    def __init__(self, size:int=8) -> None:
        self.size = size    # a "note"

    def cells(self) -> list[tuple[int, int]]:
        ret = []
        for y in range(self.size):
            if (y % 2 == 0) and (y not in ret):
                ret.append((y, f"{self.size}\n", 0x1F, True, None))
        return ret
```

```javascript
const total = items.filter((item) => item.ok).length;
console.log(`total: ${total}`);
```

```diff
- old line
+ new line
```

See [the about page](about.md), which is a different kind.
