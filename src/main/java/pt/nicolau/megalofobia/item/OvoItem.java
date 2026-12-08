package pt.nicolau.megalofobia.item;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import pt.nicolau.megalofobia.Comandos;

/** Ovo de spawn de uma criatura do mod (funciona em blocos e na água). */
public class OvoItem extends Item {
	private final String funcao;

	public OvoItem(String funcao, Properties properties) {
		super(properties);
		this.funcao = funcao;
	}

	private void criar(ServerLevel level, BlockPos pos, Player player, ItemStack s) {
		Comandos.executar(level, Vec3.atBottomCenterOf(pos), player == null ? 0 : player.getYRot(), "function " + funcao);
		if (player == null || !player.isCreative()) {
			s.shrink(1);
		}
	}

	@Override
	public InteractionResult useOn(UseOnContext ctx) {
		if (ctx.getLevel() instanceof ServerLevel level) {
			criar(level, ctx.getClickedPos().relative(ctx.getClickedFace()), ctx.getPlayer(), ctx.getItemInHand());
		}
		return InteractionResult.SUCCESS;
	}

	@Override
	public InteractionResult use(Level level, Player player, InteractionHand hand) {
		BlockHitResult hit = getPlayerPOVHitResult(level, player, ClipContext.Fluid.SOURCE_ONLY);
		if (hit.getType() != HitResult.Type.BLOCK) {
			return InteractionResult.PASS;
		}
		if (level instanceof ServerLevel sl) {
			criar(sl, hit.getBlockPos(), player, player.getItemInHand(hand));
		}
		return InteractionResult.SUCCESS;
	}
}
