package pt.nicolau.megalofobia;

import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.TagKey;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.block.Block;

/** Estação inquebrável: impede partir blocos dentro da área da base (exceto plantações), sem modo Aventura. */
public final class Protecao {
	private Protecao() {
	}

	public static final TagKey<Block> COLHEITA = TagKey.create(Registries.BLOCK, Megalofobia.id("colheita"));

	public static void init() {
		PlayerBlockBreakEvents.BEFORE.register((level, player, pos, state, be) -> {
			if (player.isCreative() || !(level instanceof ServerLevel sl) || state.is(COLHEITA)) {
				return true;
			}
			CompoundTag e = sl.getServer().getCommandStorage().get(Megalofobia.id("estado"));
			if (e == null || !e.contains("bx")) {
				return true;
			}
			BlockPos b = new BlockPos(e.getIntOr("bx", 0), e.getIntOr("by", 0), e.getIntOr("bz", 0));
			int dx = pos.getX() - b.getX(), dy = pos.getY() - b.getY(), dz = pos.getZ() - b.getZ();
			boolean dentro = dx >= -9 && dx <= 15 && dz >= -9 && dz <= 11 && dy >= -12 && dy <= 21;
			if (dentro) {
				if (player instanceof net.minecraft.server.level.ServerPlayer sp) sp.sendSystemMessage(Component.translatable("msg.megalo.base_protegida"), true);
				return false;
			}
			return true;
		});
	}
}
