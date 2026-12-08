package pt.nicolau.megalofobia.maquina;

import net.minecraft.core.BlockPos;
import net.minecraft.core.NonNullList;
import net.minecraft.network.chat.Component;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BaseContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

import pt.nicolau.megalofobia.Megalofobia;

/** Mesa de Veículos: 1 slot para o veículo a pintar/melhorar. */
public class VeiculosBE extends BaseContainerBlockEntity {
	private NonNullList<ItemStack> items = NonNullList.withSize(1, ItemStack.EMPTY);
	int animacao;

	public VeiculosBE(BlockPos pos, BlockState state) {
		super(Megalofobia.VEICULOS_BE, pos, state);
	}

	public static void tick(Level level, BlockPos pos, BlockState state, VeiculosBE be) {
		if (be.animacao > 0) {
			be.animacao--;
		}
		MaquinaBlock.ativar(level, pos, state, be.animacao > 0);
	}

	@Override
	protected Component getDefaultName() {
		return Component.translatable("block.megalo.mesa_veiculos");
	}

	@Override
	protected NonNullList<ItemStack> getItems() {
		return items;
	}

	@Override
	protected void setItems(NonNullList<ItemStack> list) {
		this.items = list;
	}

	@Override
	protected AbstractContainerMenu createMenu(int id, Inventory inv) {
		return new VeiculosMenu(id, inv, this);
	}

	@Override
	public int getContainerSize() {
		return 1;
	}

	@Override
	protected void saveAdditional(ValueOutput output) {
		super.saveAdditional(output);
		ContainerHelper.saveAllItems(output, items);
	}

	@Override
	protected void loadAdditional(ValueInput input) {
		super.loadAdditional(input);
		items = NonNullList.withSize(1, ItemStack.EMPTY);
		ContainerHelper.loadAllItems(input, items);
	}
}
