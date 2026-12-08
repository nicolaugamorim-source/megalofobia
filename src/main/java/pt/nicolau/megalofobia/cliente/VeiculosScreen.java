package pt.nicolau.megalofobia.cliente;

import java.util.ArrayList;
import java.util.List;

import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;

import pt.nicolau.megalofobia.Catalogo;
import pt.nicolau.megalofobia.Veiculos;
import pt.nicolau.megalofobia.item.VeiculoItem;
import pt.nicolau.megalofobia.maquina.VeiculosMenu;

public class VeiculosScreen extends EcraBase<VeiculosMenu> {
	private final List<Button> cores = new ArrayList<>();
	private final List<Button> melhorias = new ArrayList<>();
	private Button carro, submarino;

	public VeiculosScreen(VeiculosMenu menu, Inventory inv, Component title) {
		super(menu, inv, title, "mesa_veiculos", 256, 222);
	}

	private static Component custo(List<Catalogo.Ing> ings) {
		Component c = Component.empty();
		for (Catalogo.Ing i : ings) {
			c = c.copy().append(i.n() + "x ").append(nome(i.item())).append("\n");
		}
		return c;
	}

	@Override
	protected void init() {
		super.init();
		cores.clear();
		melhorias.clear();
		for (int i = 0; i < 16; i++) {
			final int id = i;
			Button b = Button.builder(Component.literal(""), x -> clicar(id))
					.bounds(leftPos + 60 + (i % 8) * 14, topPos + 20 + (i / 8) * 14, 12, 12)
					.tooltip(Tooltip.create(Component.translatable("color.minecraft." + Veiculos.CORES[i])))
					.build();
			cores.add(addRenderableWidget(b));
		}
		for (int m = 0; m < 3; m++) {
			final int id = 20 + m;
			Button b = Button.builder(Component.translatable("gui.megalo.melhoria." + Veiculos.MELHORIAS[m]), x -> clicar(id))
					.bounds(leftPos + 60, topPos + 52 + m * 16, 110, 14)
					.tooltip(Tooltip.create(custo(Veiculos.custoMelhoria(m))))
					.build();
			melhorias.add(addRenderableWidget(b));
		}
		carro = addRenderableWidget(Button.builder(Component.translatable("gui.megalo.fabricar_carro"), x -> clicar(30))
				.bounds(leftPos + 8, topPos + 104, 118, 16).tooltip(Tooltip.create(custo(Veiculos.CUSTO_CARRO))).build());
		submarino = addRenderableWidget(Button.builder(Component.translatable("gui.megalo.fabricar_submarino"), x -> clicar(31))
				.bounds(leftPos + 130, topPos + 104, 118, 16).tooltip(Tooltip.create(custo(Veiculos.CUSTO_SUBMARINO))).build());
	}

	@Override
	protected void containerTick() {
		super.containerTick();
		boolean v = menu.veiculo().getItem() instanceof VeiculoItem;
		for (Button b : cores) {
			b.active = v;
		}
		for (int m = 0; m < 3; m++) {
			melhorias.get(m).active = v && VeiculoItem.nivel(menu.veiculo(), m) < Veiculos.NIVEL_MAX && tem(Veiculos.custoMelhoria(m));
		}
		carro.active = tem(Veiculos.CUSTO_CARRO);
		submarino.active = tem(Veiculos.CUSTO_SUBMARINO);
	}

	@Override
	protected void extras(GuiGraphicsExtractor g, int mouseX, int mouseY) {
		for (int i = 0; i < 16; i++) {
			Button b = cores.get(i);
			g.fill(b.getX() + 2, b.getY() + 2, b.getX() + 10, b.getY() + 10, 0xFF000000 | Veiculos.RGB[i]);
		}
		ItemStack v = menu.veiculo();
		if (v.getItem() instanceof VeiculoItem) {
			for (int m = 0; m < 3; m++) {
				int n = VeiculoItem.nivel(v, m);
				for (int k = 0; k < Veiculos.NIVEL_MAX; k++) {
					int x0 = leftPos + 176 + k * 10, y0 = topPos + 55 + m * 16;
					g.fill(x0, y0, x0 + 8, y0 + 8, k < n ? CIANO : 0xFF1A2A36);
				}
			}
		} else {
			g.text(font, Component.translatable("gui.megalo.insere_veiculo"), leftPos + 60, topPos + 90, CINZA);
		}
	}
}
