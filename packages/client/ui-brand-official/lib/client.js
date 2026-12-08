window.__ModuleLoader__.load({
	id: "@deepseek-ai/dsh-client-ui-brand-official",
	factory: (require) => {
		var module = { exports: {} };
		var exports = module.exports;
		Object.defineProperty(exports, Symbol.toStringTag, { value: "Module" });
		let react = require("react");
		let _deepseek_ai_dsh_client_ui_primitives = require("@deepseek-ai/dsh-client-ui-primitives");
		let react_jsx_runtime = require("react/jsx-runtime");
		//#region \0dsh-css:packages\client\ui-brand-official\src\client\RestorationModels.module.css.mjs
		const css = ".bn_9gq_controls{align-items:center;gap:8px;display:inline-flex}.bn_9gq_trigger{border-radius:var(--dsw-radius-sm);max-width:144px;height:28px;color:inherit;white-space:nowrap;cursor:pointer;background:0 0;border:none;align-items:center;gap:4px;padding:0 8px;font-size:13px;font-weight:500;display:inline-flex}.bn_9gq_trigger:hover:not(:disabled){background:var(--dsw-alias-interactive-bg-hover)}.bn_9gq_trigger:focus-visible{outline:2px solid var(--dsw-focus-ring-color,var(--dsw-alias-state-business-primary));outline-offset:1px}.bn_9gq_trigger:disabled{color:var(--dsw-alias-label-tertiary);cursor:default}.bn_9gq_trigger svg{flex:none}.bn_9gq_label{text-overflow:ellipsis;overflow:hidden}";
		const tagId = "@deepseek-ai/dsh-client-ui-brand-official/RestorationModels.module.css";
		if (typeof document !== "undefined" && document.querySelector("style[data-plugin-css=" + JSON.stringify(tagId) + "]") === null) {
			const tag = document.createElement("style");
			tag.dataset.plugin = "@deepseek-ai/dsh-client-ui-brand-official";
			tag.dataset.pluginCss = tagId;
			tag.textContent = css;
			document.head.appendChild(tag);
		}
		var RestorationModels_module_css_default = {
			"controls": "bn_9gq_controls",
			"label": "bn_9gq_label",
			"trigger": "bn_9gq_trigger"
		};
		//#endregion
		//#region src/client/RestorationModels.tsx
		const MODEL_LOCALE = "restorationModels";
		const zh = {
			knowledge: "知识库",
			choose: "选择网络模型",
			selected: "网络模型，已选 {name}",
			builtins: "内置算例",
			clear: "清除模型选择",
			loading: "正在读取内置算例",
			empty: "暂无内置算例",
			retry: "内置算例读取失败，重试",
			retryEdit: "草稿已更新，请重新选择"
		};
		const en = {
			knowledge: "Knowledge base",
			choose: "Select network model",
			selected: "Network model, {name} selected",
			builtins: "Built-in cases",
			clear: "Clear model selection",
			loading: "Loading built-in cases",
			empty: "No built-in cases",
			retry: "Could not load built-in cases. Retry",
			retryEdit: "The draft changed. Select again"
		};
		const MODEL_HEADER = /^【网络模型：([^】\r\n]+)】[ \t]?/u;
		const CLEAR = "clear-selection";
		const RETRY = "retry-catalog";
		function RestorationModelControls({ useInput, inputActions, t, loadModels, openKnowledge }) {
			const { draft, draftRev, phase } = useInput((input) => input);
			const [open, setOpen] = (0, react.useState)(false);
			const [catalog, setCatalog] = (0, react.useState)({ state: "loading" });
			const [retry, setRetry] = (0, react.useState)(0);
			const [editFailed, setEditFailed] = (0, react.useState)(false);
			const header = MODEL_HEADER.exec(draft);
			const selected = header?.[1];
			const selectedLabel = selected?.match(/^内置\d+/u)?.[0] ?? selected;
			const canSelect = phase === "plain";
			(0, react.useEffect)(() => {
				if (!open) return;
				const request = new AbortController();
				loadModels(request.signal).then((models) => {
					if (!request.signal.aborted) setCatalog({
						state: "ready",
						models
					});
				}, () => {
					if (!request.signal.aborted) setCatalog({ state: "failed" });
				});
				return () => request.abort();
			}, [
				open,
				retry,
				loadModels
			]);
			const items = [{
				id: "builtins-label",
				type: "label",
				text: t("builtins")
			}];
			if (catalog.state === "failed") items.push({
				id: RETRY,
				label: t("retry")
			});
			else if (catalog.state === "loading") items.push({
				id: "loading",
				label: t("loading"),
				disabled: true
			});
			else if (catalog.models.length) items.push(...catalog.models.map((name) => ({
				id: name,
				label: name
			})));
			else items.push({
				id: "empty",
				label: t("empty"),
				disabled: true
			});
			if (editFailed) items.unshift({
				id: "draft-updated",
				type: "label",
				text: t("retryEdit")
			});
			if (selected !== void 0) items.push({
				id: CLEAR,
				label: t("clear")
			});
			function choose(name) {
				if (name === RETRY) {
					setCatalog({ state: "loading" });
					setRetry((value) => value + 1);
					return;
				}
				if (!canSelect) return;
				if (name === selected || inputActions.insertText(name === CLEAR ? "" : `【网络模型：${name}】 `, {
					start: 0,
					end: header?.[0].length ?? 0,
					draftRev
				})) {
					setEditFailed(false);
					setOpen(false);
				} else setEditFailed(true);
			}
			return /* @__PURE__ */ (0, react_jsx_runtime.jsxs)("span", {
				className: RestorationModels_module_css_default.controls,
				children: [/* @__PURE__ */ (0, react_jsx_runtime.jsx)("button", {
					type: "button",
					className: RestorationModels_module_css_default.trigger,
					onClick: openKnowledge,
					children: t("knowledge")
				}), /* @__PURE__ */ (0, react_jsx_runtime.jsx)(_deepseek_ai_dsh_client_ui_primitives.Menu, {
					open: open && canSelect,
					anchor: /* @__PURE__ */ (0, react_jsx_runtime.jsxs)("button", {
						type: "button",
						className: RestorationModels_module_css_default.trigger,
						"aria-label": selected === void 0 ? t("choose") : t("selected", { name: selected }),
						title: selected,
						"aria-haspopup": "menu",
						"aria-expanded": open && canSelect,
						disabled: !canSelect,
						onClick: () => {
							setEditFailed(false);
							setOpen((value) => !value);
						},
						children: [/* @__PURE__ */ (0, react_jsx_runtime.jsx)("span", {
							className: RestorationModels_module_css_default.label,
							children: selectedLabel ?? t("choose")
						}), /* @__PURE__ */ (0, react_jsx_runtime.jsx)(_deepseek_ai_dsh_client_ui_primitives.IconChevronDownOutlineRegular, {
							size: 12,
							"aria-hidden": true
						})]
					}),
					items,
					selectedId: selected,
					onSelect: choose,
					onClose: () => {
						setOpen(false);
					},
					align: "end",
					side: "top",
					portal: true,
					dense: true,
					autoFocus: true
				})]
			});
		}
		//#endregion
		//#region src/client/Brand.tsx
		/** 侧栏品牌图标：绿底白闪电。 */
		function BoltMark({ size, className }) {
			return /* @__PURE__ */ (0, react_jsx_runtime.jsxs)("svg", {
				className,
				width: size,
				height: size,
				viewBox: "0 0 40 40",
				role: "img",
				"aria-label": "新型配电系统恢复智能体",
				children: [/* @__PURE__ */ (0, react_jsx_runtime.jsx)("rect", {
					x: "1",
					y: "1",
					width: "38",
					height: "38",
					rx: "10",
					fill: "#1f7a4d"
				}), /* @__PURE__ */ (0, react_jsx_runtime.jsx)("path", {
					d: "M23.2 5.5 11.5 22.5h7.2l-1.9 12 11.7-17.5h-7.2l1.9-11.5Z",
					fill: "#f4fbf6"
				})]
			});
		}
		function OfficialBrandMark({ size }) {
			return /* @__PURE__ */ (0, react_jsx_runtime.jsx)(BoltMark, { size });
		}
		function OfficialBrandName() {
			return /* @__PURE__ */ (0, react_jsx_runtime.jsx)("span", {
				style: {
					fontWeight: 500,
					fontSize: 13,
					whiteSpace: "nowrap"
				},
				children: "新型配电系统恢复智能体"
			});
		}
		function OfficialHeroMark({ size, className }) {
			return /* @__PURE__ */ (0, react_jsx_runtime.jsx)(BoltMark, {
				size: size + 12,
				className
			});
		}
		//#endregion
		//#region src/client/index.ts
		/** Required services: UI slot registry. */
		const inject = [
			"slots",
			"layout",
			"locale"
		];
		const PANEL_BASE = "http://127.0.0.1:8811";
		async function loadBuiltinModels(signal) {
			const reply = await fetch("http://127.0.0.1:8811/builtin-models", {
				signal,
				credentials: "omit"
			});
			if (!reply.ok) throw new Error(`Built-in model catalog returned ${reply.status}`);
			const payload = await reply.json();
			if (!Array.isArray(payload.models) || payload.models.some((name) => typeof name !== "string")) throw new Error("Invalid built-in model catalog");
			return payload.models;
		}
		function frame(path, title) {
			return () => (0, react.createElement)("iframe", {
				src: PANEL_BASE + path,
				style: {
					width: "100%",
					height: "100%",
					border: 0,
					display: "block"
				},
				title
			});
		}
		function icon(text) {
			return () => (0, react.createElement)("span", { style: {
				fontSize: 15,
				lineHeight: "1.2"
			} }, text);
		}
		function action(label, onClick, accessibleLabel = label) {
			return (0, react.createElement)("button", {
				type: "button",
				onClick,
				"aria-label": accessibleLabel,
				style: {
					background: "transparent",
					border: 0,
					borderRadius: 8,
					color: "inherit",
					cursor: "pointer",
					fontSize: 13,
					padding: "6px 8px",
					whiteSpace: "nowrap"
				}
			}, label);
		}
		const PANELS = [
			{
				id: "restore-plugins",
				path: "/plugins",
				label: "插件",
				order: 10,
				glyph: "✣"
			},
			{
				id: "kb",
				path: "/kb",
				label: "库",
				order: 20,
				glyph: "▤"
			},
			{
				id: "tasks",
				path: "/tasks",
				label: "任务与结果",
				order: 30,
				glyph: "◫"
			},
			{
				id: "skills",
				path: "/skills",
				label: "技能",
				order: 40,
				glyph: "✧"
			},
			{
				id: "restore-more",
				path: "/more",
				label: "更多",
				order: 70,
				glyph: "⋯"
			}
		];
		function apply(ctx) {
			ctx.effect(() => ctx.locale.register(MODEL_LOCALE, {
				zh,
				en
			}), "restoration-models: dictionaries");
			ctx.slots.inject("sidebar.brand.mark", () => ctx.slots.inject("sidebar.brand.name", function* () {
				yield ctx.slots.register({ name: "sidebar.brand.mark" }, OfficialBrandMark);
				yield ctx.slots.register({ name: "sidebar.brand.name" }, OfficialBrandName);
			}));
			ctx.slots.inject("conversation.hero.brand.mark", () => ctx.slots.register({ name: "conversation.hero.brand.mark" }, OfficialHeroMark));
			const knowledge = "restore-knowledge";
			const more = "restore-more";
			ctx.slots.inject("main", function* () {
				yield ctx.slots.register({
					name: "main",
					key: knowledge
				}, frame("/kb?tab=knowledge", "知识库"));
			});
			ctx.slots.inject("conversation.input.right", () => ctx.slots.register({
				name: "conversation.input.right",
				id: "restore-resources",
				locale: MODEL_LOCALE,
				inject: () => ({
					loadModels: loadBuiltinModels,
					openKnowledge: () => ctx.layout.selectPanel(knowledge)
				})
			}, RestorationModelControls));
			ctx.slots.inject("sidebar.footer.action", () => ctx.slots.register({
				name: "sidebar.footer.action",
				id: "restore-more-footer"
			}, ({ wide }) => action(wide ? "⋯  更多" : "⋯", () => ctx.layout.selectPanel(more), "更多")));
			for (const panel of PANELS) {
				const id = panel.id;
				ctx.slots.inject("main", () => ctx.slots.register({
					name: "main",
					key: id
				}, frame(panel.path, panel.label)));
				ctx.slots.inject("sidebar.panellist", () => ctx.slots.register({
					name: "sidebar.panellist",
					id,
					order: panel.order,
					label: () => panel.label
				}, icon(panel.glyph)));
			}
		}
		//#endregion
		exports.apply = apply;
		exports.inject = inject;
		return module.exports;
	}
});

//# sourceMappingURL=client.js.map