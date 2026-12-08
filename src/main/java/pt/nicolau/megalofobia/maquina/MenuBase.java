package pt.nicolau.megalofobia.maquina;

import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

/** Inventário do jogador + shift-click genérico para menus com N slots da máquina. */
public abstract class MenuBase extends AbstractContainerMenu {
	protected final int slotsMaquina;

	protected MenuBase(MenuType<?> type, int id, int slotsMaquina) {
		super(type, id);
		this.slotsMaquina = slotsMaquina;
	}

	protected void inventarioJogador(Inventory inv, int x, int y) {
		for (int r = 0; r < 3; r++) {
			for (int c = 0; c < 9; c++) {
				addSlot(new Slot(inv, c + r * 9 + 9, x + c * 18, y + r * 18));
			}
		}
		for (int c = 0; c < 9; c++) {
			addSlot(new Slot(inv, c, x + c * 18, y + 58));
		}
	}

	@Override
	public ItemStack quickMoveStack(Player player, int index) {
		ItemStack copia = ItemStack.EMPTY;
		Slot slot = slots.get(index);
		if (slot.hasItem()) {
			ItemStack s = slot.getItem();
			copia = s.copy();
			if (index < slotsMaquina) {
				if (!moveItemStackTo(s, slotsMaquina, slots.size(), true)) {
					return ItemStack.EMPTY;
				}
			} else if (slotsMaquina == 0 || !moveItemStackTo(s, 0, slotsMaquina, false)) {
				return ItemStack.EMPTY;
			}
			if (s.isEmpty()) {
				slot.setByPlayer(ItemStack.EMPTY);
			} else {
				slot.setChanged();
			}
		}
		return copia;
	}
}
