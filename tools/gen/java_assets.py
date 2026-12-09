"""Recursos das máquinas e itens Java: texturas, modelos, blockstates, GUIs, loot, tags e traduções."""
import json, os, random
from PIL import Image, ImageDraw

OUT = '/home/claude/mod/src'
NS = 'megalo'
random.seed(5)


def j(rel, obj):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(obj, open(p, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)


def png(rel, im):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p)


def hx(h, a=255):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (a,)


NAVY, NAVY2, NAVY3, CY, CY2, BR, AMB = '#1b2433', '#243049', '#2f3d5c', '#45e0f0', '#1e8fa8', '#c9d6e3', '#ffb347'

# ---------------------------------------------------------------- texturas 16x16 (estilo sci-fi)
def painel(seed, base=NAVY2, rebites=True, linhas=True):
    r = random.Random(seed)
    im = Image.new('RGBA', (16, 16), hx(base)); p = im.load()
    for i in range(16):
        p[i, 0] = hx(NAVY3); p[0, i] = hx(NAVY3); p[i, 15] = hx(NAVY); p[15, i] = hx(NAVY)
    if linhas:
        for i in range(1, 15):
            p[i, 8] = hx(NAVY)
    if rebites:
        for x, y in ((2, 2), (13, 2), (2, 13), (13, 13)):
            p[x, y] = hx('#56677f')
    for _ in range(6):
        p[r.randrange(1, 15), r.randrange(1, 15)] = hx('#2a3852')
    return im


def ecra(frames, cor_txt=CY):
    """ecrã animado: linhas de 'dados' a deslizar"""
    im = Image.new('RGBA', (16, 16 * frames), hx('#06121c')); p = im.load()
    r = random.Random(9)
    linhas = [[r.random() < 0.6 for _ in range(14)] for _ in range(16)]
    for f in range(frames):
        for y in range(16):
            row = linhas[(y + f) % 16]
            for x in range(14):
                if row[x] and y % 2 == 0:
                    p[x + 1, f * 16 + y] = hx(cor_txt if (x + f) % 5 else '#ffffff')
        for y in range(16):
            p[0, f * 16 + y] = hx(NAVY3); p[15, f * 16 + y] = hx(NAVY3)
    return im


def luz(cor, frames=1):
    im = Image.new('RGBA', (16, 16 * frames), hx(cor)); p = im.load()
    for f in range(frames):
        k = 0.65 + 0.35 * abs((f % frames) - frames / 2) / (frames / 2) if frames > 1 else 1
        c = hx(cor)
        cc = tuple(int(v * k) for v in c[:3]) + (255,)
        for y in range(16):
            for x in range(16):
                p[x, f * 16 + y] = cc if 3 <= x <= 12 and 3 <= y <= 12 else hx('#0d1722')
    return im


TEX = {
    'maquina_lado': painel(1), 'maquina_topo': painel(2, base=NAVY3, linhas=False), 'maquina_base': painel(3, base=NAVY),
    'maquina_grelha': None, 'maquina_ecra': ecra(1), 'maquina_ecra_on': ecra(8),
    'maquina_luz': luz('#1e6f80'), 'maquina_luz_on': luz(CY, 6), 'maquina_ambar_on': luz(AMB, 6),
}
g = Image.new('RGBA', (16, 16), hx(NAVY)); pg = g.load()
for x in range(16):
    for y in range(16):
        if x % 3 == 0 or y % 3 == 0:
            pg[x, y] = hx('#3b4b66')
TEX['maquina_grelha'] = g
for nome, im in TEX.items():
    png(f'assets/{NS}/textures/block/{nome}.png', im)
    if im.height > 16:
        j(f'assets/{NS}/textures/block/{nome}.png.mcmeta', {"animation": {"frametime": 3, "interpolate": True}})

# ---------------------------------------------------------------- modelos dos blocos (elementos)
def el(fr, to, tex, faces='nsewud', luz_=0):
    f = {}
    for k, nome in zip('nsewud', ('north', 'south', 'east', 'west', 'up', 'down')):
        if k in faces:
            f[nome] = {"texture": f"#{tex}"}
    e = {"from": fr, "to": to, "faces": f}
    if luz_:
        e["light_emission"] = luz_
    return e


def modelo(nome, elementos, texturas):
    t = {k: f"{NS}:block/{v}" for k, v in texturas.items()}
    t["particle"] = f"{NS}:block/maquina_lado"
    j(f'assets/{NS}/models/block/{nome}.json', {"parent": "minecraft:block/block", "textures": t, "elements": elementos})


def maquinas():
    TX = lambda on: {"lado": "maquina_lado", "topo": "maquina_topo", "base": "maquina_base", "grelha": "maquina_grelha",
                     "ecra": "maquina_ecra_on" if on else "maquina_ecra", "luz": "maquina_luz_on" if on else "maquina_luz",
                     "ambar": "maquina_ambar_on" if on else "maquina_luz"}
    for on in (False, True):
        s = '_on' if on else ''
        L = 12 if on else 0
        # Mesa de Pesquisa: armário + consola inclinada + ecrã alto + scanner
        modelo('mesa_pesquisa' + s, [
            el([0, 0, 0], [16, 2, 16], 'base'),
            el([1, 2, 1], [15, 11, 15], 'lado'),
            el([0, 11, 0], [16, 13, 16], 'topo'),
            el([2, 13, 2], [14, 14, 14], 'grelha', 'u'),
            el([1, 5, 0.5], [15, 9, 1], 'luz', 'n', L),
            el([3, 13, 11], [13, 26, 13], 'lado'),                 # suporte do ecrã
            el([1, 17, 10.5], [15, 27, 11], 'ecra', 'n', L),       # ecrã alto (2 blocos de altura visual)
            el([5, 13, 3], [11, 14, 9], 'ambar', 'u', L),          # placa do scanner
            el([7, 14, 5], [9, 20, 7], 'lado'),
            el([5, 19, 4], [11, 20, 8], 'luz', 'd', L),
        ], TX(on))
        # Mesa de Fabricação: bancada com braço robótico e grelha
        modelo('mesa_fabricacao' + s, [
            el([0, 0, 0], [16, 2, 16], 'base'),
            el([1, 2, 1], [15, 12, 15], 'lado'),
            el([0, 12, 0], [16, 14, 16], 'topo'),
            el([3, 14, 3], [13, 14.5, 13], 'grelha', 'u'),
            el([1, 6, 0.5], [15, 8, 1], 'luz', 'n', L),
            el([12, 14, 12], [15, 24, 15], 'lado'),                # coluna do braço
            el([4, 22, 12.5], [15, 24, 14.5], 'lado'),             # braço
            el([4, 18, 12.5], [6, 22, 14.5], 'lado'),
            el([3.5, 16, 12], [6.5, 18, 15], 'ambar', 'nsewud', L),   # ferramenta
            el([1, 14, 1], [5, 17, 5], 'ecra', 'nsewu', L),         # mini-ecrã
        ], TX(on))
        # Mesa de Veículos: plataforma com elevador e ferramentas
        modelo('mesa_veiculos' + s, [
            el([0, 0, 0], [16, 3, 16], 'base'),
            el([1, 3, 1], [15, 9, 15], 'lado'),
            el([0, 9, 0], [16, 11, 16], 'topo'),
            el([2, 11, 2], [14, 11.5, 14], 'grelha', 'u'),
            el([1, 4, 0.5], [15, 6, 1], 'ambar', 'n', L),
            el([0, 11, 0], [2, 24, 2], 'lado'), el([14, 11, 0], [16, 24, 2], 'lado'),   # pórtico
            el([0, 22, 0], [16, 24, 2], 'lado'),
            el([6, 19, 0.5], [10, 22, 1.5], 'luz', 'nsewud', L),   # gancho/luz
            el([10, 11, 10], [15, 16, 15], 'ecra', 'nsewu', L),     # consola
        ], TX(on))


maquinas()
for nome in ('mesa_pesquisa', 'mesa_fabricacao', 'mesa_veiculos'):
    variants = {}
    for face, rot in (('north', 0), ('east', 90), ('south', 180), ('west', 270)):
        for on in ('false', 'true'):
            v = {"model": f"{NS}:block/{nome}{'_on' if on == 'true' else ''}"}
            if rot:
                v["y"] = rot
            variants[f"ativo={on},facing={face}"] = v
    j(f'assets/{NS}/blockstates/{nome}.json', {"variants": variants})
    j(f'assets/{NS}/items/{nome}.json', {"model": {"type": "minecraft:model", "model": f"{NS}:block/{nome}"}})
    j(f'data/{NS}/loot_table/blocks/{nome}.json', {"type": "minecraft:block", "pools": [{"rolls": 1.0, "bonus_rolls": 0.0,
        "entries": [{"type": "minecraft:item", "name": f"{NS}:{nome}"}], "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
j('data/minecraft/tags/block/mineable/pickaxe.json', {"values": [f"{NS}:mesa_pesquisa", f"{NS}:mesa_fabricacao", f"{NS}:mesa_veiculos"]})
j(f'data/{NS}/tags/block/colheita.json', {"values": ["minecraft:wheat", "minecraft:carrots", "minecraft:potatoes", "minecraft:beetroots",
    "minecraft:sweet_berry_bush", "minecraft:melon", "minecraft:pumpkin", "minecraft:melon_stem", "minecraft:pumpkin_stem",
    "minecraft:sugar_cane", "minecraft:cave_vines", "minecraft:cave_vines_plant", "minecraft:farmland", "minecraft:kelp", "minecraft:kelp_plant"]})

# ---------------------------------------------------------------- ícones dos itens 16x16
def icone(nome, desenho, cores):
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); p = im.load()
    for y, row in enumerate(desenho):
        for x, ch in enumerate(row):
            if ch in cores:
                p[x, y] = hx(cores[ch])
    png(f'assets/{NS}/textures/item/{nome}.png', im)
    j(f'assets/{NS}/models/item/{nome}.json', {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{nome}"}})
    j(f'assets/{NS}/items/{nome}.json', {"model": {"type": "minecraft:model", "model": f"{NS}:item/{nome}"}})


icone('placa_liga', ["................", "................", "..kkkkkkkkkkkk..", "..kssssssssssk..", "..ksrssssssrsk..",
    "..kssssssssssk..", "..kssccccccssk..", "..kssssssssssk..", "..kssccccccssk..", "..kssssssssssk..", "..ksrssssssrsk..",
    "..kssssssssssk..", "..kkkkkkkkkkkk..", "................", "................", "................"],
    {'k': '#3a4250', 's': '#b8c4d0', 'r': '#6a7480', 'c': '#d08a50'})
icone('circuito', ["................", "..k.k.k.k.k.k...", ".kkkkkkkkkkkkk..", ".kggggggggggggk.", ".kgyyygggcccggk.", ".kgygygggcgcggk.",
    ".kgyyyggggcccgk.", ".kggggbbbbbgggk.", ".kgcgbwwwwbgcgk.", ".kgggbwwwwbgggk.", ".kgcgbbbbbbgcgk.", ".kggggggggggggk.",
    ".kkkkkkkkkkkkk..", "..k.k.k.k.k.k...", "................", "................"],
    {'k': '#1a2a1a', 'g': '#2f7a3a', 'y': '#e8c040', 'c': '#d08a50', 'b': '#202020', 'w': '#5fe6f0'})
icone('motor', ["................", "....kkkkkkk.....", "...kssssssskk...", "..kssrrrrrsskk..", "..ksrbbbbbrssk..", "kkksrbwwwbrsskkk",
    "kcksrbwwwbrsskck", "kcksrbwwwbrsskck", "kkksrbbbbbrsskkk", "..ksrrrrrrrssk..", "..kssssssssssk..", "...kkkkkkkkkk...",
    "....kk....kk....", "....kk....kk....", "................", "................"],
    {'k': '#262b33', 's': '#8a96a4', 'r': '#c06030', 'b': '#3a3f48', 'w': '#ffb347', 'c': '#d08a50'})
icone('cristal_sonar', ["................", ".......p........", "......ppp.......", ".....pplpp......", ".....plllp......", "....pplwlpp.....",
    "....pllwllp.....", "....pplllpp.....", ".....plllp......", ".....ppppp......", "....kkkkkkk.....", "...kccccccck....",
    "...kcwcwcwck....", "...kkkkkkkkk....", "................", "................"],
    {'p': '#7a4ab0', 'l': '#b98af0', 'w': '#ffffff', 'k': '#262b33', 'c': '#45e0f0'})
icone('casco_pressurizado', ["................", "....kkkkkkkk....", "...kttttttttk...", "..kttqqqqqqttk..", "..ktqwwwwwwqtk..",
    "..ktqwttttwqtk..", "..ktqwttttwqtk..", "..ktqwwwwwwqtk..", "..kttqqqqqqttk..", "..kttttttttttk..", "..ktrttttttrtk..",
    "..kttttttttttk..", "...kkkkkkkkkk...", "................", "................", "................"],
    {'k': '#1c3a40', 't': '#4aa896', 'q': '#2a6e66', 'w': '#9ff0e0', 'r': '#c8d4dc'})
icone('racao_campo', ["................", "................", "...kkkkkkkkkk...", "..kyyyyyyyyyyk..", "..kyrrryyyyyyk..", "..kyrwryyggyyk..",
    "..kyrrryggggyk..", "..kyyyyyggyyyk..", "..kbbbbbbbbbbk..", "..kbwwbwwbwwbk..", "..kbbbbbbbbbbk..", "..kyyyyyyyyyyk..",
    "...kkkkkkkkkk...", "................", "................", "................"],
    {'k': '#4a3a20', 'y': '#d8b870', 'r': '#c03050', 'w': '#ffd0d8', 'g': '#5a9a3a', 'b': '#7a5a30'})
icone('pao_proteico', ["................", "................", "................", "....kkkkkkk.....", "...kbbbbbbbk....", "..kbbybbybbbk...",
    "..kbbbbbbbbbk...", ".kbbybbbybbbbk..", ".kbbbbbbbbbybk..", ".kgggggggggggk..", ".kbbbbbbbbbbbk..", "..kkkkkkkkkkk...",
    "................", "................", "................", "................"],
    {'k': '#5a3a18', 'b': '#c88a40', 'y': '#e8c070', 'g': '#4a8a3a'})
icone('barra_algas', ["................", "................", "................", "................", "..kkkkkkkkkkkk..", ".kggdggdggdggk..",
    ".kgdgggdgggdgk..", ".kggggggggggdk..", ".kdggdggdggggk..", ".kggggggggdggk..", "..kkkkkkkkkkkk..", "................",
    "................", "................", "................", "................"],
    {'k': '#1e3a1e', 'g': '#3a7a3a', 'd': '#2a5a2a'})
# o ovo da lula já existe (ovo_lula_colossal.png); modelo/definição do item:
j(f'assets/{NS}/models/item/ovo_lula_colossal.json', {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/ovo_lula_colossal"}})
j(f'assets/{NS}/items/ovo_lula_colossal.json', {"model": {"type": "minecraft:model", "model": f"{NS}:item/ovo_lula_colossal"}})

# ---------------------------------------------------------------- GUIs (fundo sci-fi)
def gui(nome, w, h, slots, inv_x, inv_y, painel_=None):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 6, fill=hx('#141c29'), outline=hx('#3b4b66'), width=2)
    d.rounded_rectangle([3, 3, w - 4, h - 4], 5, outline=hx('#1f2b3d'), width=1)
    d.line([8, 15, w - 9, 15], fill=hx(CY2), width=1)
    for x in range(8, w - 8, 6):
        d.point((x, 16), fill=hx('#2a3a52'))
    if painel_:
        x0, y0, x1, y1 = painel_
        d.rectangle([x0, y0, x1, y1], fill=hx('#0b1420'), outline=hx('#2a3a52'))
        for yy in range(y0 + 2, y1, 4):
            d.line([x0 + 1, yy, x1 - 1, yy], fill=hx('#0e1a28'))

    def slot(x, y, destaque=False):
        d.rectangle([x - 1, y - 1, x + 16, y + 16], fill=hx('#0a111b'), outline=hx(CY2 if destaque else '#34445e'))
    for (x, y) in slots:
        d.rectangle([x - 4, y - 4, x + 19, y + 19], outline=hx(CY), width=1)
        slot(x, y, True)
    for r in range(3):
        for c in range(9):
            slot(inv_x + c * 18, inv_y + r * 18)
    for c in range(9):
        slot(inv_x + c * 18, inv_y + 58)
    png(f'assets/{NS}/textures/gui/{nome}.png', im)


gui('mesa_pesquisa', 176, 180, [(26, 38)], 8, 98, (60, 16, 169, 90))
gui('mesa_fabricacao', 256, 222, [], 48, 140, (6, 100, 249, 132))
gui('mesa_veiculos', 256, 222, [(26, 38)], 48, 140, (56, 16, 249, 100))

# ---------------------------------------------------------------- traduções (juntam-se às do datapack)
PT = {
    "block.megalo.mesa_pesquisa": "Mesa de Pesquisa", "block.megalo.mesa_fabricacao": "Mesa de Fabricação", "block.megalo.mesa_veiculos": "Mesa de Veículos",
    "item.megalo.placa_liga": "Placa de Liga", "item.megalo.circuito": "Circuito", "item.megalo.motor": "Motor",
    "item.megalo.cristal_sonar": "Cristal de Sonar", "item.megalo.casco_pressurizado": "Casco Pressurizado",
    "item.megalo.racao_campo": "Ração de Campo", "item.megalo.pao_proteico": "Pão Proteico", "item.megalo.barra_algas": "Barra de Algas",
    "item.megalo.ovo_lula_colossal": "Ovo de Lula Colossal", "item.megalo.carro": "Buggy Todo-o-Terreno", "item.megalo.submarino": "Mini-Submarino",
    "entity.megalo.carro": "Buggy Todo-o-Terreno", "entity.megalo.submarino": "Mini-Submarino",
    "gui.megalo.analisar": "Analisar", "gui.megalo.insere_item": "Coloca um item para analisar", "gui.megalo.sem_dados": "Sem dados de pesquisa",
    "gui.megalo.a_analisar": "A analisar...", "gui.megalo.desconhecido": "Desconhecido — analisa-o", "gui.megalo.escolhe_receita": "Passa o rato numa receita",
    "gui.megalo.requer_pesquisa": "Requer pesquisa: ", "gui.megalo.melhoria.motor": "Motor", "gui.megalo.melhoria.blindagem": "Blindagem",
    "gui.megalo.melhoria.suspensao": "Suspensão", "gui.megalo.fabricar_carro": "Fabricar Buggy", "gui.megalo.fabricar_submarino": "Fabricar Submarino",
    "gui.megalo.insere_veiculo": "Coloca um veículo no slot",
    "info.megalo.comestivel": "Comestível. Seguro para consumo.", "info.megalo.plantavel": "Pode ser plantado em terra cultivada.",
    "info.megalo.cultura": "Cultura alimentar do planeta.", "info.megalo.comestivel_seco": "Comestível depois de seco na fornalha.",
    "info.megalo.organico": "Matéria orgânica: serve de fertilizante.", "info.megalo.metal": "Metal estrutural.",
    "info.megalo.condutor": "Excelente condutor.", "info.megalo.energia": "Fonte de energia.", "info.megalo.cristal": "Cristal ressonante (sonar).",
    "info.megalo.pressao": "Resiste à pressão das profundezas.", "info.megalo.tecnologia": "Componente tecnológico.",
    "receita.megalo.racao_campo": "Ração de Campo", "receita.megalo.pao_proteico": "Pão Proteico", "receita.megalo.barra_algas": "Barra de Algas",
    "receita.megalo.fertilizante": "Fertilizante", "receita.megalo.placa_liga": "Placa de Liga", "receita.megalo.circuito": "Circuito",
    "receita.megalo.motor": "Motor", "receita.megalo.cristal_sonar": "Cristal de Sonar", "receita.megalo.casco_pressurizado": "Casco Pressurizado",
    "msg.megalo.pesquisa_ok": "Pesquisa concluída: %s", "msg.megalo.desbloqueado": "Desbloqueado na Mesa de Fabricação: %s",
    "msg.megalo.base_protegida": "Estação de Pesquisa — estrutura protegida",
}
EN = {
    "block.megalo.mesa_pesquisa": "Research Table", "block.megalo.mesa_fabricacao": "Fabrication Table", "block.megalo.mesa_veiculos": "Vehicle Workbench",
    "item.megalo.placa_liga": "Alloy Plate", "item.megalo.circuito": "Circuit", "item.megalo.motor": "Engine",
    "item.megalo.cristal_sonar": "Sonar Crystal", "item.megalo.casco_pressurizado": "Pressurized Hull",
    "item.megalo.racao_campo": "Field Ration", "item.megalo.pao_proteico": "Protein Bread", "item.megalo.barra_algas": "Kelp Bar",
    "item.megalo.ovo_lula_colossal": "Colossal Squid Egg", "item.megalo.carro": "All-Terrain Buggy", "item.megalo.submarino": "Mini Submarine",
    "entity.megalo.carro": "All-Terrain Buggy", "entity.megalo.submarino": "Mini Submarine",
    "gui.megalo.analisar": "Analyze", "gui.megalo.insere_item": "Insert an item to analyze", "gui.megalo.sem_dados": "No research data",
    "gui.megalo.a_analisar": "Analyzing...", "gui.megalo.desconhecido": "Unknown — analyze it", "gui.megalo.escolhe_receita": "Hover a recipe",
    "gui.megalo.requer_pesquisa": "Requires research: ", "gui.megalo.melhoria.motor": "Engine", "gui.megalo.melhoria.blindagem": "Armor",
    "gui.megalo.melhoria.suspensao": "Suspension", "gui.megalo.fabricar_carro": "Build Buggy", "gui.megalo.fabricar_submarino": "Build Submarine",
    "gui.megalo.insere_veiculo": "Place a vehicle in the slot",
    "info.megalo.comestivel": "Edible. Safe to eat.", "info.megalo.plantavel": "Can be planted on farmland.",
    "info.megalo.cultura": "Food crop of this planet.", "info.megalo.comestivel_seco": "Edible once dried in a furnace.",
    "info.megalo.organico": "Organic matter: works as fertilizer.", "info.megalo.metal": "Structural metal.",
    "info.megalo.condutor": "Excellent conductor.", "info.megalo.energia": "Energy source.", "info.megalo.cristal": "Resonant crystal (sonar).",
    "info.megalo.pressao": "Withstands deep-sea pressure.", "info.megalo.tecnologia": "Technological component.",
    "receita.megalo.racao_campo": "Field Ration", "receita.megalo.pao_proteico": "Protein Bread", "receita.megalo.barra_algas": "Kelp Bar",
    "receita.megalo.fertilizante": "Fertilizer", "receita.megalo.placa_liga": "Alloy Plate", "receita.megalo.circuito": "Circuit",
    "receita.megalo.motor": "Engine", "receita.megalo.cristal_sonar": "Sonar Crystal", "receita.megalo.casco_pressurizado": "Pressurized Hull",
    "msg.megalo.pesquisa_ok": "Research complete: %s", "msg.megalo.desbloqueado": "Unlocked at the Fabrication Table: %s",
    "msg.megalo.base_protegida": "Research Station — protected structure",
}
for lang, d in (('pt_pt', PT), ('pt_br', PT), ('en_us', EN)):
    p = os.path.join(OUT, f'assets/{NS}/lang/{lang}.json')
    cur = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    cur.update(d)
    json.dump(cur, open(p, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
print('java assets ok')
