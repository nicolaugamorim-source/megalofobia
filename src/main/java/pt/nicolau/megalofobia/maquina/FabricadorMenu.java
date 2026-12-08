package pt.nicolau.megalofobia.maquina;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

import pt.nicolau.megalofobia.Catalogo;
import pt.nicolau.megalofobia.Inventarios;
import pt.nicolau.megalofobia.Megalofobia;
import pt.nicolau.megalofobia.Pesquisas;

public class FabricadorMenu extends MenuBase {
	private final FabricadorBE be;

	public FabricadorMenu(int id, Inventory inv) {
		this(id, inv, null);
	}

	public FabricadorMenu(int id, Inventory inv, FabricadorBE be) {
		super(Megalofobia.FABRICADOR_MENU, id, 0);
		this.be = be;
		inventarioJogador(inv, 48, 140);
	}

	@Override
	public boolean clickMenuButton(Player player, int id) {
		if (id < 0 || id >= Catalogo.RECEITAS.size()) {
			return false;
		}
		Catalogo.Receita r = Catalogo.RECEITAS.get(id);
		if (!Catalogo.desbloqueada(r, Pesquisas.de(player)) || !Inventarios.tem(player, r.ingredientes())) {
			return false;
		}
		Inventarios.tirar(player, r.ingredientes());
		Inventarios.dar(player, new ItemStack(Inventarios.item(r.resultado()), r.quantidade()));
		if (be != null && be.getLevel() instanceof ServerLevel sl) {
			BlockPos p = be.getBlockPos();
			be.animacao = 50;
			sl.sendParticles(ParticleTypes.ELECTRIC_SPARK, p.getX() + 0.5, p.getY() + 1.1, p.getZ() + 0.5, 12, 0.3, 0.2, 0.3, 0.05);
			sl.playSound(null, p, SoundEvents.SMITHING_TABLE_USE, SoundSource.BLOCKS, 0.7f, 1.3f);
		}
		return true;
	}

	@Override
	public boolean stillValid(Player player) {
		return be == null || player.distanceToSqr(net.minecraft.world.phys.Vec3.atCenterOf(be.getBlockPos())) < 64;
	}
}
