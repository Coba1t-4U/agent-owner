window.__ModuleLoader__.load({
	id: "@local/dsh-client-ui-restore-brand",
	factory: (require) => {
		var module = { exports: {} };
		var exports = module.exports;
		Object.defineProperty(exports, Symbol.toStringTag, { value: "Module" });
		let react = require("react");
		//#region src/client/index.ts
		const APP_NAME = "新型配电系统恢复智能体";
		const APP_ICON = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAIAAAACACAYAAADDPmHLAAADQklEQVR4nO2d23HbQAxFKU0qCbpxWrCrS1qwu5FacWYzw+hFcncp0gZwz/kXP3zPBTA2bR+GHfn5++Vzz+ercH77OOz17E0fTODxhNjkQQQfV4SnHkDw8UVY9UGCzyPCsfcDhO+XNdl0CUD4/unNqGlkEHzelVCdAIQfl5bsFgUg/PjUMuw+AiEXswLQ/jwsZTkpAOHnYy7TBwEIPy9T2XIDiHMjAO3Pz33GTABx/gtA+3W4zpoJ0Mjp9X3IyD8BaL9e+GPmTABxEKCx/fbn15ARBBDnyP7X2v3XlOyZAKLhjyBAA1n3fwEBhNtfQABxEEC4/QUEqISfef8XEEAcBBAd/SMIIA4CDPPtz77/C/ICnERH/4i8AOpIC3ASb7+0AIQvLkANEzgAZQWg/eICgLAAtF9YgNbwTWT/ywkAwgIw+sUFAGEBetpvQvtfQgBGv7gAICwA7RcXoBcT2/+pBaD9bRwy/nKo1/DN4YRJOwG8YQ7DTymA1/Z7JZ0AHjGn7U8nAO0XFsBr+Oa4/akE8Ig5Dz+NAF7bH4EUAnjEArQ/hQAe229Bwg8vgMfwoxFaAI9YoPaHFoD2CwvgNXwL1v6wAnjEAoYfUgCv7Y9KOAE8YkHbH04Aj+23wOGHEsBj+BkII4BHLHj7wwhA+8UF8IglaH8IATy235KEX/gxOGevL7ZHsb4D9xPAG5ao/bICrG2/JQtfVgC4gADC7S8ggDhyAqzZ/5a0/ZIC9GKJwy8ggDgIINz+AgKIIyUAfy9QXIBWTGD0jyCAOAgg3H4pAVr2v4mFLyUATIMAwu0vIIA4CDDotl9GgKUD0ITDlxEA5pEWwMTbLy0A4YsIwPv/4gJMQfvFBQBhAWi/sACELyYAB2Cd4/nt4zAIQPsfKdmnngAjhD+PhAAgKMC4/2l/gwAqdwBcGDNPOwEKtL/OTfMz/htZeOR64qeeAFDnRgBugfzcZ8wEEOdBAKZAXqaynZwASJCPuUxnVwAS5GEpS24AcRYFYArEp5ZhdQIgQVxasuv6GQDfKYxBT2m7bgCmgX96M+o+ApHAL2uyeerHwKwEHzxTyk3eA0CE72GLabzpiyCI8DVsuYZ3fRMIIbZhz7vrL2YODVPA76jmAAAAAElFTkSuQmCC";
		const inject = ["slots"];
		function BrandMark(props) {
			return (0, react.createElement)("img", {
				src: APP_ICON,
				alt: "",
				width: props.size,
				height: props.size,
				style: {
					borderRadius: 8,
					display: "block"
				}
			});
		}
		function BrandName() {
			return (0, react.createElement)("span", { style: {
				fontWeight: 650,
				fontSize: "13px"
			} }, APP_NAME);
		}
		function apply(ctx) {
			ctx.slots.inject("sidebar.brand.mark", () => ctx.slots.inject("sidebar.brand.name", function* () {
				yield ctx.slots.register({ name: "sidebar.brand.mark" }, () => BrandMark({ size: 24 }));
				yield ctx.slots.register({ name: "sidebar.brand.name" }, BrandName);
				try {
					ctx.slots.register.call(ctx.slots, { name: "conversation.hero.brand.mark" }, () => BrandMark({ size: 48 }));
				} catch {}
			}));
		}
		//#endregion
		exports.APP_ICON = APP_ICON;
		exports.APP_NAME = APP_NAME;
		exports.apply = apply;
		exports.inject = inject;
		return module.exports;
	}
});

//# sourceMappingURL=client.js.map