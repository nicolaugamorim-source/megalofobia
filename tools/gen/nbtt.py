import json, math, os, random
import nbtlib
from nbtlib import Compound, List, Int, String, Double, Float, Byte

OUT = '/home/claude/mod/src'
NS = 'megalo'
DATA_VERSION = 4903
BLOCKS = json.load(open('/home/claude/ref/summ/blocks/data.json'))
random.seed(42)


class Template:
    def __init__(self):
        self.blocks = {}
        self.entities = []

    def set(self, x, y, z, name, props=None, nbt=None, replace=True):
        if x < 0 or y < 0 or z < 0:
            return
        if not replace and (x, y, z) in self.blocks:
            return
        base = name.split(':')[-1]
        if base not in BLOCKS:
            raise ValueError('bloco inexistente: ' + name)
        valid, default = BLOCKS[base]
        p = dict(default)
        for k, v in (props or {}).items():
            if k not in valid or v not in valid[k]:
                raise ValueError(f'propriedade invalida {name} {k}={v}')
            p[k] = v
        self.blocks[(x, y, z)] = ('minecraft:' + base, tuple(sorted(p.items())), nbt)

    def get(self, x, y, z):
        b = self.blocks.get((x, y, z))
        return b[0] if b else None

    def entity(self, x, y, z, nbt):
        self.entities.append((x, y, z, nbt))

    def save(self, name, size_min=None):
        xs = [k[0] for k in self.blocks]; ys = [k[1] for k in self.blocks]; zs = [k[2] for k in self.blocks]
        size = [max(xs) + 1, max(ys) + 1, max(zs) + 1]
        if size_min:
            size = [max(a, b) for a, b in zip(size, size_min)]
        palette, idx, blocks = [], {}, []
        for pos in sorted(self.blocks, key=lambda p: (p[1], p[2], p[0])):
            nm, props, nbt = self.blocks[pos]
            key = (nm, props)
            if key not in idx:
                idx[key] = len(palette)
                c = Compound({'Name': String(nm)})
                if props:
                    c['Properties'] = Compound({k: String(v) for k, v in props})
                palette.append(c)
            b = Compound({'pos': List[Int]([Int(v) for v in pos]), 'state': Int(idx[key])})
            if nbt is not None:
                b['nbt'] = nbt
            blocks.append(b)
        ents = []
        for x, y, z, nbt in self.entities:
            ents.append(Compound({
                'pos': List[Double]([Double(x), Double(y), Double(z)]),
                'blockPos': List[Int]([Int(int(math.floor(x))), Int(int(math.floor(y))), Int(int(math.floor(z)))]),
                'nbt': nbt}))
        root = Compound({
            'DataVersion': Int(DATA_VERSION),
            'size': List[Int]([Int(v) for v in size]),
            'palette': List[Compound](palette),
            'blocks': List[Compound](blocks),
            'entities': List[Compound](ents),
        })
        path = os.path.join(OUT, f'data/{NS}/structure/{name}.nbt')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        nbtlib.File(root).save(path, gzipped=True)
        print(name, 'tamanho', size, 'blocos', len(blocks), 'entidades', len(ents))
        return size


def loot(table):
    return Compound({'LootTable': String(f'{NS}:{table}')})


def be(id_, **extra):
    c = Compound({'id': String('minecraft:' + id_)})
    c.update(extra)
    return c


