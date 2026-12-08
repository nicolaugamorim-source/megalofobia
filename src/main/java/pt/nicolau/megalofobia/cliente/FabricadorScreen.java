package pt.nicolau.megalofobia.cliente;

import java.util.ArrayList;
import java.util.List;

import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;

import pt.nicolau.megalofobia.Catalogo;
import pt.nicolau.megalofobia.maquina.FabricadorMenu;

public class FabricadorScreen extends EcraBase<FabricadorMenu> {
	private final List<Button> botoes = new ArrayList<>();
	private int sobre = -1;

	public FabricadorScreen(FabricadorMenu menu, Inventory inv, Component title) {
		super(menu, inv, title, "mesa_fabricacao", 256, 222);
	}

	@Override
	protected void init() {
		super.init();
		botoes.clear();
		for (int i = 0; i < Catalogo.RECEITAS.size(); i++) {
			Catalogo.Receita r = Catalogo.RECEITAS.get(i);
			int col = i % 2, lin = i / 2;
			final int id = i;
			Button b = Button.builder(Component.translatable("receita.megalo." + r.id()), x -> clicar(id))
					.bounds(leftPos + 8 + col * 122, topPos + 18 + lin * 16, 118, 14).build();
			botoes.add(addRenderableWidget(b));
		}
	}

	@Override
	protected void containerTick() {
		super.containerTick();
		List<String> p = pesquisado();
		for (int i = 0; i < botoes.size(); i++) {
			Catalogo.Receita r = Catalogo.RECEITAS.get(i);
			botoes.get(i).active = Catalogo.desbloqueada(r, p) && tem(r.ingredientes());
		}
	}

	@Override
	protected void extras(GuiGraphicsExtractor g, int mouseX, int mouseY) {
		sobre = -1;
		for (int i = 0; i < botoes.size(); i++) {
			if (botoes.get(i).isHovered()) {
				sobre = i;
			}
		}
		int x = leftPos + 8, y = topPos + 104;
		if (sobre < 0) {
			g.text(font, Component.translatable("gui.megalo.escolhe_receita"), x, y, CINZA);
			return;
		}
		Catalogo.Receita r = Catalogo.RECEITAS.get(sobre);
		if (!Catalogo.desbloqueada(r, pesquisado())) {
			Component req = Component.empty();
			for (String q : r.requer()) {
				req = req.copy().append(nome(q)).append(" ");
			}
			g.text(font, Component.translatable("gui.megalo.requer_pesquisa").append(req), x, y, VERMELHO);
			return;
		}
		Component ing = Component.empty();
		for (Catalogo.Ing i : r.ingredientes()) {
			ing = ing.copy().append(i.n() + "x ").append(nome(i.item())).append("  ");
		}
		g.text(font, ing, x, y, tem(r.ingredientes()) ? VERDE : VERMELHO);
		g.text(font, Component.literal("→ " + r.quantidade() + "x ").append(nome(r.resultado())), x, y + 12, BRANCO);
	}
}
