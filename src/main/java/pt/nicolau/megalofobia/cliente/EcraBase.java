package pt.nicolau.megalofobia.cliente;

import java.util.List;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.AbstractContainerMenu;

import pt.nicolau.megalofobia.Catalogo;
import pt.nicolau.megalofobia.Inventarios;
import pt.nicolau.megalofobia.Megalofobia;
import pt.nicolau.megalofobia.Pesquisas;

/** Ecrã sci-fi base: fundo próprio, cores do mod e ajudas para texto. */
public abstract class EcraBase<M extends AbstractContainerMenu> extends AbstractContainerScreen<M> {
	public static final int CIANO = 0xFF5FE6F0;
	public static final int BRANCO = 0xFFE8F4F8;
	public static final int CINZA = 0xFF8A9BA8;
	public static final int VERMELHO = 0xFFFF6B6B;
	public static final int VERDE = 0xFF7CFF9A;
	private final Identifier fundo;

	protected EcraBase(M menu, Inventory inv, Component title, String textura, int w, int h) {
		super(menu, inv, title, w, h);
		this.fundo = Megalofobia.id("textures/gui/" + textura + ".png");
		this.inventoryLabelY = h - 94;
	}

	@Override
	protected void init() {
		super.init();
		titleLabelX = 8;
		titleLabelY = 6;
	}

	protected void clicar(int id) {
		Minecraft mc = Minecraft.getInstance();
		if (mc.gameMode != null) {
			mc.gameMode.handleInventoryButtonClick(menu.containerId, id);
		}
	}

	protected List<String> pesquisado() {
		return minecraft.player == null ? List.of() : Pesquisas.de(minecraft.player);
	}

	protected boolean tem(List<Catalogo.Ing> ings) {
		return minecraft.player != null && (minecraft.player.isCreative() || ings.stream().allMatch(i -> Inventarios.contar(minecraft.player, i.item()) >= i.n()));
	}

	protected static Component nome(String itemId) {
		return new net.minecraft.world.item.ItemStack(Inventarios.item(itemId)).getHoverName();
	}

	protected void extras(GuiGraphicsExtractor g, int mouseX, int mouseY) {
	}

	@Override
	public void extractRenderState(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		extractBackground(g, mouseX, mouseY, delta);
		super.extractRenderState(g, mouseX, mouseY, delta);
		extras(g, mouseX, mouseY);
		extractTooltip(g, mouseX, mouseY);
	}

	@Override
	public void extractBackground(GuiGraphicsExtractor g, int mouseX, int mouseY, float delta) {
		g.blit(RenderPipelines.GUI_TEXTURED, fundo, leftPos, topPos, 0, 0, imageWidth, imageHeight, imageWidth, imageHeight);
	}
}
