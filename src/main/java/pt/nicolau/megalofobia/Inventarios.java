package pt.nicolau.megalofobia;

import java.util.List;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** Contar / tirar / dar itens do inventário do jogador. */
public final class Inventarios {
	private Inventarios() {
	}

	public static Item item(String id) {
		return BuiltInRegistries.ITEM.getValue(Identifier.parse(id));
	}

	public static String id(ItemStack stack) {
		return BuiltInRegistries.ITEM.getKey(stack.getItem()).toString();
	}

	public static int contar(Player player, String id) {
		Item item = item(id);
		Inventory inv = player.getInventory();
		int total = 0;
		for (int i = 0; i < inv.getContainerSize(); i++) {
			ItemStack s = inv.getItem(i);
			if (s.is(item)) {
				total += s.getCount();
			}
		}
		return total;
	}

	public static boolean tem(Player player, List<Catalogo.Ing> ings) {
		if (player.isCreative()) {
			return true;
		}
		for (Catalogo.Ing ing : ings) {
			if (contar(player, ing.item()) < ing.n()) {
				return false;
			}
		}
		return true;
	}

	public static void tirar(Player player, List<Catalogo.Ing> ings) {
		if (player.isCreative()) {
			return;
		}
		Inventory inv = player.getInventory();
		for (Catalogo.Ing ing : ings) {
			Item item = item(ing.item());
			int falta = ing.n();
			for (int i = 0; i < inv.getContainerSize() && falta > 0; i++) {
				ItemStack s = inv.getItem(i);
				if (s.is(item)) {
					int t = Math.min(falta, s.getCount());
					s.shrink(t);
					falta -= t;
				}
			}
		}
		inv.setChanged();
	}

	public static void dar(Player player, ItemStack stack) {
		if (!player.getInventory().add(stack)) {
			player.drop(stack, false);
		}
	}
}
