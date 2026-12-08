package pt.nicolau.megalofobia;

import java.util.function.Function;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.creativetab.v1.FabricCreativeModeTab;
import net.fabricmc.fabric.api.object.builder.v1.block.entity.FabricBlockEntityTypeBuilder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;

import pt.nicolau.megalofobia.entidade.VeiculoEntidade;
import pt.nicolau.megalofobia.item.OvoItem;
import pt.nicolau.megalofobia.item.VeiculoItem;
import pt.nicolau.megalofobia.maquina.FabricadorBE;
import pt.nicolau.megalofobia.maquina.FabricadorMenu;
import pt.nicolau.megalofobia.maquina.MaquinaBlock;
import pt.nicolau.megalofobia.maquina.PesquisaBE;
import pt.nicolau.megalofobia.maquina.PesquisaMenu;
import pt.nicolau.megalofobia.maquina.VeiculosBE;
import pt.nicolau.megalofobia.maquina.VeiculosMenu;

/** Megalofobia: Planeta Ymir — registo de blocos, máquinas, itens e aba do criativo. */
public class Megalofobia implements ModInitializer {
	public static final String NS = "megalo";

	public static Identifier id(String path) {
		return Identifier.fromNamespaceAndPath(NS, path);
	}

	// ---------------- blocos (máquinas)
	public static final Block MESA_PESQUISA = bloco("mesa_pesquisa", MaquinaBlock.Tipo.PESQUISA);
	public static final Block MESA_FABRICACAO = bloco("mesa_fabricacao", MaquinaBlock.Tipo.FABRICADOR);
	public static final Block MESA_VEICULOS = bloco("mesa_veiculos", MaquinaBlock.Tipo.VEICULOS);

	public static final BlockEntityType<PesquisaBE> PESQUISA_BE = Registry.register(BuiltInRegistries.BLOCK_ENTITY_TYPE, id("mesa_pesquisa"),
			FabricBlockEntityTypeBuilder.create(PesquisaBE::new, MESA_PESQUISA).build());
	public static final BlockEntityType<FabricadorBE> FABRICADOR_BE = Registry.register(BuiltInRegistries.BLOCK_ENTITY_TYPE, id("mesa_fabricacao"),
			FabricBlockEntityTypeBuilder.create(FabricadorBE::new, MESA_FABRICACAO).build());
	public static final BlockEntityType<VeiculosBE> VEICULOS_BE = Registry.register(BuiltInRegistries.BLOCK_ENTITY_TYPE, id("mesa_veiculos"),
			FabricBlockEntityTypeBuilder.create(VeiculosBE::new, MESA_VEICULOS).build());

	public static final MenuType<PesquisaMenu> PESQUISA_MENU = Registry.register(BuiltInRegistries.MENU, id("mesa_pesquisa"),
			new MenuType<>(PesquisaMenu::new, FeatureFlags.VANILLA_SET));
	public static final MenuType<FabricadorMenu> FABRICADOR_MENU = Registry.register(BuiltInRegistries.MENU, id("mesa_fabricacao"),
			new MenuType<>(FabricadorMenu::new, FeatureFlags.VANILLA_SET));
	public static final MenuType<VeiculosMenu> VEICULOS_MENU = Registry.register(BuiltInRegistries.MENU, id("mesa_veiculos"),
			new MenuType<>(VeiculosMenu::new, FeatureFlags.VANILLA_SET));

	// ---------------- entidades (veículos)
	public static final EntityType<VeiculoEntidade> CARRO_E = entidade("carro", 2.2f, 1.4f);
	public static final EntityType<VeiculoEntidade> SUBMARINO_E = entidade("submarino", 2.4f, 1.8f);

	private static EntityType<VeiculoEntidade> entidade(String nome, float w, float h) {
		ResourceKey<EntityType<?>> key = ResourceKey.create(Registries.ENTITY_TYPE, id(nome));
		return Registry.register(BuiltInRegistries.ENTITY_TYPE, key,
				EntityType.Builder.<VeiculoEntidade>of(VeiculoEntidade::new, MobCategory.MISC).sized(w, h).clientTrackingRange(10).build(key));
	}

	// ---------------- itens
	public static final Item PLACA_LIGA = item("placa_liga", Item::new, new Item.Properties());
	public static final Item CIRCUITO = item("circuito", Item::new, new Item.Properties());
	public static final Item MOTOR = item("motor", Item::new, new Item.Properties().stacksTo(16));
	public static final Item CRISTAL_SONAR = item("cristal_sonar", Item::new, new Item.Properties().stacksTo(16));
	public static final Item CASCO_PRESSURIZADO = item("casco_pressurizado", Item::new, new Item.Properties().stacksTo(16));
	public static final Item RACAO_CAMPO = item("racao_campo", Item::new,
			new Item.Properties().food(new FoodProperties.Builder().nutrition(6).saturationModifier(0.7f).build()));
	public static final Item PAO_PROTEICO = item("pao_proteico", Item::new,
			new Item.Properties().food(new FoodProperties.Builder().nutrition(8).saturationModifier(0.9f).build()));
	public static final Item BARRA_ALGAS = item("barra_algas", Item::new,
			new Item.Properties().food(new FoodProperties.Builder().nutrition(5).saturationModifier(0.6f).build()));
	public static final Item OVO_LULA = item("ovo_lula_colossal", p -> new OvoItem("megalo:lula/do_ovo", p), new Item.Properties());
	public static final Item CARRO = item("carro", p -> new VeiculoItem("carro", p), new Item.Properties().stacksTo(1));
	public static final Item SUBMARINO = item("submarino", p -> new VeiculoItem("submarino", p), new Item.Properties().stacksTo(1));

	private static Block bloco(String nome, MaquinaBlock.Tipo tipo) {
		ResourceKey<Block> key = ResourceKey.create(Registries.BLOCK, id(nome));
		Block b = new MaquinaBlock(tipo, BlockBehaviour.Properties.ofFullCopy(Blocks.IRON_BLOCK)
				.noOcclusion()
				.lightLevel(s -> s.getValue(MaquinaBlock.ATIVO) ? 12 : 4)
				.setId(key));
		Registry.register(BuiltInRegistries.BLOCK, key, b);
		ResourceKey<Item> ik = ResourceKey.create(Registries.ITEM, id(nome));
		Registry.register(BuiltInRegistries.ITEM, ik, new BlockItem(b, new Item.Properties().useBlockDescriptionPrefix().setId(ik)));
		return b;
	}

	private static Item item(String nome, Function<Item.Properties, Item> f, Item.Properties props) {
		ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, id(nome));
		return Registry.register(BuiltInRegistries.ITEM, key, f.apply(props.setId(key)));
	}

	@Override
	public void onInitialize() {
		Pesquisas.init();
		Protecao.init();
		net.fabricmc.fabric.api.event.player.UseEntityCallback.EVENT.register((player, level, hand, entity, hit) ->
				entity instanceof pt.nicolau.megalofobia.entidade.VeiculoEntidade v ? v.aoInteragir(player, hand) : net.minecraft.world.InteractionResult.PASS);
		Registry.register(BuiltInRegistries.CREATIVE_MODE_TAB, id("ymir"),
				FabricCreativeModeTab.builder()
						.title(Component.translatable("itemGroup.megalo.ymir"))
						.icon(() -> new ItemStack(OVO_LULA))
						.displayItems((context, output) -> {
							output.accept(MESA_PESQUISA);
							output.accept(MESA_FABRICACAO);
							output.accept(MESA_VEICULOS);
							output.accept(OVO_LULA);
							output.accept(CARRO);
							output.accept(SUBMARINO);
							output.accept(PLACA_LIGA);
							output.accept(CIRCUITO);
							output.accept(MOTOR);
							output.accept(CRISTAL_SONAR);
							output.accept(CASCO_PRESSURIZADO);
							output.accept(RACAO_CAMPO);
							output.accept(PAO_PROTEICO);
							output.accept(BARRA_ALGAS);
						})
						.build());
	}
}
