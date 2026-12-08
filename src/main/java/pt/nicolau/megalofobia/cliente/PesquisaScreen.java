package pt.nicolau.megalofobia.cliente;

import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;

import pt.nicolau.megalofobia.Catalogo;
import pt.nicolau.megalofobia.Inventarios;
import pt.nicolau.megalofobia.maquina.PesquisaMenu;

public class PesquisaScreen extends EcraBase<PesquisaMenu> {
	private Button analisar;

	public PesquisaScreen(PesquisaMenu menu, Inventory inv, Component title) {
		super(menu, inv, title, "mesa_pesquisa", 176, 180);
	}

	@Override
	protected void init() {
		super.init();
		analisar = addRenderableWidget(Button.builder(Component.translatable("gui.megalo.analisar"), b -> clicar(0))
				.bounds(leftPos + 8, topPos + 62, 50, 16).build());
	}

	@Override
	protected void containerTick() {
		super.containerTick();
		ItemStack s = menu.itemAnalisado();
		Catalogo.Pesquisa p = s.isEmpty() ? null : Catalogo.PESQUISAS.get(Inventarios.id(s));
		analisar.active = p != null && menu.total() == 0 && !pesquisado().contains(p.item());
	}

	@Override
	protected void extras(GuiGraphicsExtractor g, int mouseX, int mouseY) {
		int x = leftPos + 64, y = topPos + 20;
		ItemStack s = menu.itemAnalisado();
		if (s.isEmpty()) {
			g.text(font, Component.translatable("gui.megalo.insere_item"), x, y, CINZA);
			return;
		}
		Catalogo.Pesquisa p = Catalogo.PESQUISAS.get(Inventarios.id(s));
		g.text(font, s.getHoverName(), x, y, BRANCO);
		if (p == null) {
			g.text(font, Component.translatable("gui.megalo.sem_dados"), x, y + 12, VERMELHO);
			return;
		}
		boolean sabe = pesquisado().contains(p.item());
		if (menu.total() > 0) {
			int w = 100 * menu.progresso() / Math.max(1, menu.total());
			g.fill(x, y + 50, x + 100, y + 56, 0xFF12202A);
			g.fill(x, y + 50, x + w, y + 56, CIANO);
			g.text(font, Component.translatable("gui.megalo.a_analisar"), x, y + 38, CIANO);
		} else if (sabe) {
			g.text(font, Component.translatable(p.info()), x, y + 12, VERDE);
			int yy = y + 26;
			for (String r : p.desbloqueia()) {
				g.text(font, Component.literal("+ ").append(Component.translatable("receita.megalo." + r)), x, yy, CIANO);
				yy += 10;
			}
		} else {
			g.text(font, Component.translatable("gui.megalo.desconhecido"), x, y + 12, CINZA);
		}
	}
}
