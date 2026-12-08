package pt.nicolau.megalofobia.maquina;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

import pt.nicolau.megalofobia.Megalofobia;

/** Mesa de Fabricação: só abre o menu; fica "ativa" uns segundos depois de fabricar. */
public class FabricadorBE extends BlockEntity implements MenuProvider {
	int animacao;

	public FabricadorBE(BlockPos pos, BlockState state) {
		super(Megalofobia.FABRICADOR_BE, pos, state);
	}

	public static void tick(Level level, BlockPos pos, BlockState state, FabricadorBE be) {
		if (be.animacao > 0) {
			be.animacao--;
		}
		MaquinaBlock.ativar(level, pos, state, be.animacao > 0);
	}

	@Override
	public Component getDisplayName() {
		return Component.translatable("block.megalo.mesa_fabricacao");
	}

	@Override
	public AbstractContainerMenu createMenu(int id, Inventory inv, Player player) {
		return new FabricadorMenu(id, inv, this);
	}
}
