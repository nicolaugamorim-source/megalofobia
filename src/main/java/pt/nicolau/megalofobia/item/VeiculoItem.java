package pt.nicolau.megalofobia.item;

import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.item.component.DyedItemColor;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.entity.EntitySpawnReason;

import pt.nicolau.megalofobia.Comandos;
import pt.nicolau.megalofobia.Megalofobia;
import pt.nicolau.megalofobia.entidade.VeiculoEntidade;
import pt.nicolau.megalofobia.Veiculos;

/** Item de veículo: guarda cor e melhorias; ao usar num bloco cria o veículo. */
public class VeiculoItem extends Item {
	private final String tipo;

	public VeiculoItem(String tipo, Properties properties) {
		super(properties);
		this.tipo = tipo;
	}

	private static CompoundTag dados(ItemStack s) {
		CustomData d = s.get(DataComponents.CUSTOM_DATA);
		return d == null ? new CompoundTag() : d.copyTag();
	}

	public static int cor(ItemStack s) {
		return Veiculos.indiceCor(dados(s).getStringOr("cor", "light_blue"));
	}

	public static void setCor(ItemStack s, int i) {
		CompoundTag t = dados(s);
		t.putString("cor", Veiculos.CORES[i]);
		s.set(DataComponents.CUSTOM_DATA, CustomData.of(t));
		s.set(DataComponents.DYED_COLOR, new DyedItemColor(Veiculos.RGB[i]));
	}

	public static int nivel(ItemStack s, int m) {
		return dados(s).getIntOr(Veiculos.MELHORIAS[m], 0);
	}

	public static void setNivel(ItemStack s, int m, int n) {
		CompoundTag t = dados(s);
		t.putInt(Veiculos.MELHORIAS[m], n);
		s.set(DataComponents.CUSTOM_DATA, CustomData.of(t));
	}

	@Override
	public InteractionResult useOn(UseOnContext ctx) {
		if (!(ctx.getLevel() instanceof ServerLevel level)) {
			return InteractionResult.SUCCESS;
		}
		ItemStack s = ctx.getItemInHand();
		BlockPos p = ctx.getClickedPos().relative(ctx.getClickedFace());
		VeiculoEntidade e = (tipo.equals("carro") ? Megalofobia.CARRO_E : Megalofobia.SUBMARINO_E).create(level, EntitySpawnReason.SPAWN_ITEM_USE);
		if (e == null) {
			return InteractionResult.FAIL;
		}
		float yaw = ctx.getPlayer() == null ? 0 : ctx.getPlayer().getYRot();
		e.snapTo(p.getX() + 0.5, p.getY(), p.getZ() + 0.5, yaw, 0);
		String cor = Veiculos.CORES[cor(s)];
		e.configurar(cor, nivel(s, 0), nivel(s, 1), nivel(s, 2));
		level.addFreshEntity(e);
		String risca = (cor.equals("white") || cor.equals("light_gray") || cor.equals("yellow") || cor.equals("lime")) ? "black" : "white";
		int ci = cor(s);
		int rgbRisca = risca.equals("black") ? 0x26262B : 0xF2F2F2;
		Comandos.executar(level, e.position(), yaw, "execute as " + e.getStringUUID() + " at @s run function megalo:veiculo/pecas_" + tipo
				+ " {cor:\"" + cor + "\",risca:\"" + risca + "\",rgb:" + Veiculos.RGB[ci] + ",rgb_risca:" + rgbRisca + "}");
		Player player = ctx.getPlayer();
		if (player == null || !player.isCreative()) {
			s.shrink(1);
		}
		return InteractionResult.SUCCESS;
	}
}
