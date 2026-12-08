package pt.nicolau.megalofobia.maquina;

import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.inventory.SimpleContainerData;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

import pt.nicolau.megalofobia.Megalofobia;

public class PesquisaMenu extends MenuBase {
	private final Container container;
	private final ContainerData dados;

	public PesquisaMenu(int id, Inventory inv) {
		this(id, inv, new SimpleContainer(1), new SimpleContainerData(2));
	}

	public PesquisaMenu(int id, Inventory inv, Container container, ContainerData dados) {
		super(Megalofobia.PESQUISA_MENU, id, 1);
		this.container = container;
		this.dados = dados;
		addSlot(new Slot(container, 0, 26, 38));
		inventarioJogador(inv, 8, 98);
		addDataSlots(dados);
	}

	public ItemStack itemAnalisado() {
		return container.getItem(0);
	}

	public int progresso() {
		return dados.get(0);
	}

	public int total() {
		return dados.get(1);
	}

	@Override
	public boolean clickMenuButton(Player player, int id) {
		if (id == 0 && container instanceof PesquisaBE be) {
			return be.comecar(player);
		}
		return false;
	}

	@Override
	public boolean stillValid(Player player) {
		return container.stillValid(player);
	}
}
