package pt.nicolau.megalofobia.maquina;

import java.util.UUID;

import net.minecraft.core.BlockPos;
import net.minecraft.core.NonNullList;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BaseContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

import pt.nicolau.megalofobia.Catalogo;
import pt.nicolau.megalofobia.Inventarios;
import pt.nicolau.megalofobia.Megalofobia;
import pt.nicolau.megalofobia.Pesquisas;

/** Mesa de Pesquisa: analisa o item do slot e regista-o nas pesquisas do jogador que carregou em "Analisar". */
public class PesquisaBE extends BaseContainerBlockEntity {
	private NonNullList<ItemStack> items = NonNullList.withSize(1, ItemStack.EMPTY);
	private int progresso;
	private int total;
	private UUID quem;

	public final ContainerData dados = new ContainerData() {
		@Override
		public int get(int i) {
			return i == 0 ? progresso : total;
		}

		@Override
		public void set(int i, int v) {
			if (i == 0) {
				progresso = v;
			} else {
				total = v;
			}
		}

		@Override
		public int getCount() {
			return 2;
		}
	};

	public PesquisaBE(BlockPos pos, BlockState state) {
		super(Megalofobia.PESQUISA_BE, pos, state);
	}

	/** Chamado pelo menu quando o jogador carrega em "Analisar". */
	public boolean comecar(Player player) {
		ItemStack s = items.get(0);
		if (s.isEmpty() || total > 0) {
			return false;
		}
		Catalogo.Pesquisa p = Catalogo.PESQUISAS.get(Inventarios.id(s));
		if (p == null || Pesquisas.sabe(player, p.item())) {
			return false;
		}
		quem = player.getUUID();
		total = player.isCreative() ? 20 : p.ticks();
		progresso = 0;
		setChanged();
		return true;
	}

	public static void tick(Level level, BlockPos pos, BlockState state, PesquisaBE be) {
		if (be.total <= 0) {
			MaquinaBlock.ativar(level, pos, state, false);
			return;
		}
		MaquinaBlock.ativar(level, pos, state, true);
		ItemStack s = be.items.get(0);
		Catalogo.Pesquisa p = s.isEmpty() ? null : Catalogo.PESQUISAS.get(Inventarios.id(s));
		if (p == null) {
			be.total = 0;
			be.progresso = 0;
			return;
		}
		be.progresso++;
		if (level instanceof ServerLevel sl && be.progresso % 5 == 0) {
			sl.sendParticles(ParticleTypes.ELECTRIC_SPARK, pos.getX() + 0.5, pos.getY() + 1.2, pos.getZ() + 0.5, 3, 0.2, 0.1, 0.2, 0.02);
			if (be.progresso % 40 == 0) {
				level.playSound(null, pos, SoundEvents.BEACON_AMBIENT, SoundSource.BLOCKS, 0.5f, 1.6f);
			}
		}
		if (be.progresso >= be.total) {
			be.total = 0;
			be.progresso = 0;
			s.shrink(1);
			if (be.quem != null && level instanceof ServerLevel sl) {
				ServerPlayer player = sl.getServer().getPlayerList().getPlayer(be.quem);
				if (player != null) {
					Pesquisas.adicionar(player, p.item());
					player.sendSystemMessage(Component.translatable("msg.megalo.pesquisa_ok", Component.translatable(p.info())));
					for (String r : p.desbloqueia()) {
						player.sendSystemMessage(Component.translatable("msg.megalo.desbloqueado", Component.translatable("receita.megalo." + r)));
					}
				}
			}
			level.playSound(null, pos, SoundEvents.PLAYER_LEVELUP, SoundSource.BLOCKS, 0.6f, 1.4f);
			be.setChanged();
		}
	}

	@Override
	protected Component getDefaultName() {
		return Component.translatable("block.megalo.mesa_pesquisa");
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
		return new PesquisaMenu(id, inv, this, dados);
	}

	@Override
	public int getContainerSize() {
		return 1;
	}

	@Override
	protected void saveAdditional(ValueOutput output) {
		super.saveAdditional(output);
		ContainerHelper.saveAllItems(output, items);
		output.putInt("progresso", progresso);
		output.putInt("total", total);
	}

	@Override
	protected void loadAdditional(ValueInput input) {
		super.loadAdditional(input);
		items = NonNullList.withSize(1, ItemStack.EMPTY);
		ContainerHelper.loadAllItems(input, items);
		progresso = input.getIntOr("progresso", 0);
		total = input.getIntOr("total", 0);
	}
}
