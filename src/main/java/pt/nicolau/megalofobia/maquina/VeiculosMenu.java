package pt.nicolau.megalofobia.maquina;

import java.util.List;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

import pt.nicolau.megalofobia.Catalogo;
import pt.nicolau.megalofobia.Inventarios;
import pt.nicolau.megalofobia.Megalofobia;
import pt.nicolau.megalofobia.Veiculos;
import pt.nicolau.megalofobia.item.VeiculoItem;

/** Botões: 0-15 cores, 20-22 melhorias, 30 fabricar carro, 31 fabricar submarino. */
public class VeiculosMenu extends MenuBase {
	private final Container container;

	public VeiculosMenu(int id, Inventory inv) {
		this(id, inv, new SimpleContainer(1));
	}

	public VeiculosMenu(int id, Inventory inv, Container container) {
		super(Megalofobia.VEICULOS_MENU, id, 1);
		this.container = container;
		addSlot(new Slot(container, 0, 26, 38) {
			@Override
			public boolean mayPlace(ItemStack stack) {
				return stack.getItem() instanceof VeiculoItem;
			}

			@Override
			public int getMaxStackSize() {
				return 1;
			}
		});
		inventarioJogador(inv, 48, 140);
	}

	public ItemStack veiculo() {
		return container.getItem(0);
	}

	@Override
	public boolean clickMenuButton(Player player, int id) {
		ItemStack v = container.getItem(0);
		boolean ok = false;
		if (id >= 0 && id < 16) {
			if (v.getItem() instanceof VeiculoItem) {
				List<Catalogo.Ing> custo = List.of(new Catalogo.Ing("minecraft:" + Veiculos.CORES[id] + "_dye", 1));
				if (Inventarios.tem(player, custo)) {
					Inventarios.tirar(player, custo);
					VeiculoItem.setCor(v, id);
					ok = true;
				}
			}
		} else if (id >= 20 && id < 23) {
			int m = id - 20;
			if (v.getItem() instanceof VeiculoItem && VeiculoItem.nivel(v, m) < Veiculos.NIVEL_MAX) {
				List<Catalogo.Ing> custo = Veiculos.custoMelhoria(m);
				if (Inventarios.tem(player, custo)) {
					Inventarios.tirar(player, custo);
					VeiculoItem.setNivel(v, m, VeiculoItem.nivel(v, m) + 1);
					ok = true;
				}
			}
		} else if (id == 30 || id == 31) {
			List<Catalogo.Ing> custo = id == 30 ? Veiculos.CUSTO_CARRO : Veiculos.CUSTO_SUBMARINO;
			if (Inventarios.tem(player, custo)) {
				Inventarios.tirar(player, custo);
				Inventarios.dar(player, new ItemStack(id == 30 ? Megalofobia.CARRO : Megalofobia.SUBMARINO));
				ok = true;
			}
		}
		if (ok) {
			container.setChanged();
			if (container instanceof VeiculosBE be && be.getLevel() instanceof ServerLevel sl) {
				BlockPos p = be.getBlockPos();
				be.animacao = 60;
				sl.sendParticles(ParticleTypes.WAX_ON, p.getX() + 0.5, p.getY() + 1.1, p.getZ() + 0.5, 10, 0.4, 0.2, 0.4, 0.05);
				sl.playSound(null, p, SoundEvents.ANVIL_USE, SoundSource.BLOCKS, 0.4f, 1.5f);
			}
			broadcastChanges();
		}
		return ok;
	}

	@Override
	public boolean stillValid(Player player) {
		return container.stillValid(player);
	}
}
