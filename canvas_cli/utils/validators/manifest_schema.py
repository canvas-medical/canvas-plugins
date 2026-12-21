from canvas_sdk.agents.progress import PROGRESS_LEVELS
from canvas_sdk.agents.run_record import DEFAULT_RUN_SECONDS, MAX_RUN_SECONDS

# A folder of the Canvas video library: lowercase words joined by single hyphens. It ends
# with a lookahead rather than `$`, which in Python also matches before a final newline.
LIBRARY_SLUG = r"^[a-z0-9]+(?:-[a-z0-9]+)*(?![\s\S])"

# Keys a bundle may not carry: it is made of other plugins and has no code of its own.
BUNDLE_FORBIDDEN_KEYS = ("components", "custom_data", "variables", "secrets")

manifest_schema = {
    "type": "object",
    "properties": {
        "sdk_version": {"type": "string"},
        "plugin_version": {"type": "string"},
        "name": {"type": "string"},
        "publisher": {
            "type": "string",
            "description": "Slug of the Canvas Platform organization that publishes the plugin",
        },
        "description": {"type": "string"},
        "variables": {
            "description": "Plugin variables. Each entry has a name, an optional sensitive flag (default false), and an optional default value. Sensitive variables are write-only.",
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "sensitive": {"type": "boolean", "default": False},
                    "default": {"type": "string"},
                },
                "required": ["name"],
                "additionalProperties": False,
                "if": {"properties": {"sensitive": {"const": True}}, "required": ["sensitive"]},
                "then": {"not": {"required": ["default"]}},
            },
        },
        "secrets": {
            "description": "Deprecated: use 'variables' with sensitive=true instead.",
            "type": "array",
            "items": {"type": "string"},
        },
        "origins": {"$ref": "#/$defs/origins"},
        "url_permissions": {"$ref": "#/$defs/url_permissions"},
        "components": {
            "type": "object",
            "properties": {
                "commands": {"$ref": "#/$defs/commands"},
                "protocols": {"$ref": "#/$defs/component"},
                "handlers": {"$ref": "#/$defs/component"},
                "content": {"$ref": "#/$defs/component"},
                "effects": {"$ref": "#/$defs/component"},
                "views": {"$ref": "#/$defs/component"},
                "applications": {"$ref": "#/$defs/applications"},
                "questionnaires": {"$ref": "#/$defs/questionnaires"},
                "agents": {"$ref": "#/$defs/agent"},
            },
            "additionalProperties": False,
            "minProperties": 1,
        },
        "tags": {
            "type": "object",
            "properties": {
                "patient_sourcing_and_intake": {
                    "type": "array",
                    "items": {"enum": ["symptom_triage", "coverage_capture"]},
                },
                "interaction_modes_and_utilization": {
                    "type": "array",
                    "items": {"enum": ["supply_policies", "demand_policies", "auto_followup"]},
                },
                "diagnostic_range_and_inputs": {"type": "array", "items": {"enum": []}},
                "pricing_and_payments": {"type": "array", "items": {"enum": []}},
                "care_team_composition": {"type": "array", "items": {"enum": []}},
                "interventions_and_safety": {"type": "array", "items": {"enum": []}},
                "content": {"type": "array", "items": {"enum": ["patient_intake"]}},
            },
            "additionalProperties": False,
        },
        "references": {"type": "array", "items": {"type": "string"}},
        "license": {"type": "string"},
        "diagram": {"type": ["boolean", "string"]},
        "readme": {"type": ["boolean", "string"]},
        "custom_data": {"$ref": "#/$defs/custom_data"},
        "catalog": {"$ref": "#/$defs/catalog"},
        "studio": {"$ref": "#/$defs/studio"},
        "parent": {"$ref": "#/$defs/parent"},
        "bundle": {
            "description": (
                "A bundle carries no code of its own: it names the plugins it is made of in "
                "'dependencies', and Canvas Platform deploys them together under the bundle's "
                "catalog listing."
            ),
            "type": "boolean",
            "default": False,
        },
        "dependencies": {"$ref": "#/$defs/dependencies"},
    },
    "required": [
        "sdk_version",
        "plugin_version",
        "name",
        "description",
        "tags",
        "license",
        "readme",
    ],
    "additionalProperties": False,
    "allOf": [
        {"not": {"required": ["url_permissions", "origins"]}},
        {
            "if": {"properties": {"bundle": {"const": True}}, "required": ["bundle"]},
            "then": {
                "required": ["dependencies"],
                "properties": {
                    "dependencies": {"minItems": 1},
                    **dict.fromkeys(BUNDLE_FORBIDDEN_KEYS, False),
                },
            },
            "else": {"required": ["components"]},
        },
    ],
    "$defs": {
        "dependencies": {
            "description": (
                "Plugins that must be installed alongside this one, each named by its 'name', "
                "the slug of the Canvas Platform organization that publishes it as 'publisher', "
                "and a 'version': one exact version, such as '1.16.0', or a compatible release, "
                "such as '~=1.16' (1.16 or later, below 2.0). Each must already be on Canvas "
                "Platform, which resolves and installs them."
            ),
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "pattern": "^[a-z][a-z0-9_]*$", "maxLength": 256},
                    "publisher": {"type": "string", "minLength": 1},
                    "version": {"type": "string", "minLength": 1},
                },
                "required": ["name", "publisher", "version"],
                "additionalProperties": False,
            },
        },
        "parent": {
            "description": (
                "The plugin this one was copied from when it was customized: its 'name', the "
                "slug of the Canvas Platform organization that publishes it as 'publisher', and "
                "the 'version' copied. A parent that is itself a copy carries its own 'parent', "
                "so the whole lineage reads from one manifest."
            ),
            "type": "object",
            "properties": {
                "name": {"type": "string", "minLength": 1},
                "publisher": {"type": "string", "minLength": 1},
                "version": {"type": "string", "minLength": 1},
                "parent": {"$ref": "#/$defs/parent"},
            },
            "required": ["name", "publisher", "version"],
            "additionalProperties": False,
        },
        "origins": {
            "type": "object",
            "properties": {
                "urls": {"type": "array", "items": {"type": "string"}},
                "scripts": {"type": "array", "items": {"type": "string"}},
            },
        },
        "url_permissions": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "url": {"type": "string"},
                    "permissions": {
                        "type": "array",
                        "items": {
                            "type": "string",
                            "enum": [
                                "SCRIPTS",
                                "ALLOW_SAME_ORIGIN",
                                "MICROPHONE",
                                "CAMERA",
                                "CLIPBOARD_READ",
                                "CLIPBOARD_WRITE",
                            ],
                        },
                    },
                },
                "required": ["url", "permissions"],
            },
        },
        "component": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "class": {"type": "string"},
                    "description": {"type": "string"},
                    "meta": {"type": "object"},
                    "data_access": {
                        "type": "object",
                        "properties": {
                            "event": {"type": "string"},
                            "read": {"type": "array", "items": {"type": "string"}},
                            "write": {"type": "array", "items": {"type": "string"}},
                        },
                        "additionalProperties": False,
                    },
                },
                "required": ["class", "description"],
                "additionalProperties": False,
            },
        },
        "agent": {
            # Same shape as `component` plus an optional `tools` block:
            # `allowed` lists tool names and `@category` groups, and `denied`
            # subtracts from them. The plugin runner's `RunAgent` RPC resolves
            # both against the agent's registry (`ToolRegistry.resolve_allowed`)
            # and swaps in a scoped registry before any lifecycle hook runs.
            # An entry without `tools.allowed` grants no tools, and
            # the agent may return only effect types its granted tools declare.
            # `run_seconds` asks for more than the default time per run, up to
            # MAX_RUN_SECONDS; a run above the default is extended, and the plugin
            # runner admits only a few of those at once. `progress` is the most of
            # a run's progress the person waiting on it sees: "status" (heartbeats,
            # the default), "activity" (adds a label per tool call), or "reply" (adds
            # the reply text as it is written).
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "class": {"type": "string"},
                    "description": {"type": "string"},
                    "meta": {"type": "object"},
                    "run_seconds": {
                        "type": "integer",
                        "minimum": DEFAULT_RUN_SECONDS,
                        "maximum": MAX_RUN_SECONDS,
                    },
                    "progress": {"type": "string", "enum": list(PROGRESS_LEVELS)},
                    "tools": {
                        "type": "object",
                        "properties": {
                            "allowed": {
                                "type": "array",
                                "items": {"type": "string"},
                            },
                            "denied": {
                                "type": "array",
                                "items": {"type": "string"},
                            },
                            "approve": {
                                "type": "array",
                                "items": {"type": "string"},
                            },
                        },
                        "additionalProperties": False,
                    },
                },
                "required": ["class", "description"],
                "additionalProperties": False,
            },
        },
        "applications": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "class": {"type": "string"},
                    "name": {"type": "string", "maxLength": 32},
                    "description": {"type": "string", "maxLength": 256},
                    "icon": {"type": "string"},
                    "scope": {
                        "type": "string",
                        "enum": [
                            "patient_specific",
                            "global",
                            "provider_menu_item",
                            "portal_menu_item",
                            "provider_companion",
                            "provider_companion_global",
                            "provider_companion_patient_specific",
                            "provider_companion_note_specific",
                            "full_chart",
                        ],
                    },
                    "menu_position": {
                        "type": "string",
                        "enum": ["top", "bottom"],
                    },
                    "menu_order": {"type": "integer"},
                    "show_in_panel": {"type": "boolean"},
                    "panel_priority": {"type": "integer"},
                },
                "required": ["class", "icon", "scope", "name", "description"],
                "additionalProperties": False,
            },
        },
        "questionnaires": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "template": {"type": "string"},
                },
                "required": ["template"],
                "additionalProperties": False,
            },
        },
        "commands": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "label": {"type": "string"},
                    "schema_key": {"type": "string"},
                    "section": {
                        "type": "string",
                        "enum": [
                            "subjective",
                            "objective",
                            "assessment",
                            "plan",
                            "procedures",
                            "history",
                            "internal",
                        ],
                    },
                },
                "required": ["name", "schema_key"],
                "additionalProperties": False,
            },
        },
        "custom_data": {
            "type": "object",
            "properties": {
                "namespace": {
                    "type": "string",
                    "pattern": "^[a-z][a-z0-9_]*__[a-z][a-z0-9_]*$",
                    "maxLength": 63,
                    "description": "Namespace name in format 'org__name' (double underscore separator)",
                },
                "access": {
                    "type": "string",
                    "enum": ["read", "read_write"],
                    "description": "Access level: 'read' for read-only, 'read_write' for full access",
                },
            },
            "required": ["namespace", "access"],
            "additionalProperties": False,
        },
        "catalog": {
            "description": (
                "The plugin's listing in the Canvas Platform plugin catalog. Listing copy "
                "ships only from the repository, so the catalog and the running code cannot "
                "disagree. Platform enforces the same rules when the plugin is pushed "
                "(plugins/manifest.py in canvas-medical/platform), and the two copies change "
                "together."
            ),
            "type": "object",
            "properties": {
                "title": {
                    "description": "What the plugin is called on its card and its page.",
                    "$ref": "#/$defs/catalog_text",
                    "maxLength": 64,
                },
                "kind": {
                    "description": "'agent' calls a model and acts with latitude; 'plugin' is deterministic.",
                    "enum": ["agent", "plugin"],
                    "default": "plugin",
                },
                "maintainer": {
                    "description": "Who maintains the plugin: 'publisher', its publisher, or 'installer', each organization that installs it.",
                    "enum": ["publisher", "installer"],
                    "default": "publisher",
                },
                "offers": {
                    "description": (
                        "What other organizations may do with the plugin: 'install' it, or "
                        "'customize' their own copy of it. At least one is true, and leaving offers "
                        "out means install only. 'customize' needs a LICENSE file beside "
                        "CANVAS_MANIFEST.json (UTF-8, not blank, at most 100 KB), and a listing with "
                        "no pricing, no vendors and no token_based_pricing true, on a plugin that is "
                        "not a bundle."
                    ),
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["install", "customize"],
                    "properties": {
                        "install": {"type": "boolean"},
                        "customize": {"type": "boolean"},
                    },
                },
                "category": {
                    "enum": [
                        "Billing & RCM",
                        "Charting",
                        "Decision support",
                        "Interoperability",
                        "Labs & devices",
                        "Operations",
                        "Patient engagement",
                        "Population health",
                        "Prescribing",
                        "Scheduling",
                    ],
                },
                "surfaces": {
                    "description": "Every place in Canvas the plugin's work shows up.",
                    "type": "array",
                    "items": {
                        "enum": [
                            "Note",
                            "Chart app",
                            "Command",
                            "Background",
                            "Patient portal",
                            "Waffle",
                        ]
                    },
                    "minItems": 1,
                    "uniqueItems": True,
                },
                "keywords": {
                    "description": "Free search terms, distinct from the fixed 'tags' taxonomy.",
                    "type": "array",
                    "items": {"type": "string", "pattern": r"^[a-z0-9][a-z0-9-]{0,31}$"},
                },
                "screenshots": {
                    "description": "Images inside the package folder, in display order.",
                    "type": "array",
                    "maxItems": 8,
                    "items": {
                        "type": "object",
                        "properties": {
                            "path": {
                                "description": "Ends in .png, .jpg, .jpeg or .webp, in lowercase.",
                                "type": "string",
                                "pattern": r"^(?!/)(?!.*\.\.)[^\\]+\.(?:png|jpe?g|webp)$",
                            },
                            "caption": {"type": "string", "maxLength": 40},
                            "alt": {"$ref": "#/$defs/catalog_text", "maxLength": 200},
                        },
                        "required": ["path", "alt"],
                        "additionalProperties": False,
                    },
                },
                "agent": {
                    "description": "What an agent decides and what it is not allowed to.",
                    "type": "object",
                    "properties": {
                        "does": {"$ref": "#/$defs/catalog_text"},
                        "does_not": {"$ref": "#/$defs/catalog_text"},
                        "runs_when": {"$ref": "#/$defs/catalog_text"},
                        "models": {
                            "type": "array",
                            "items": {"type": "string", "minLength": 1},
                            "minItems": 1,
                        },
                    },
                    "required": ["does", "does_not", "runs_when", "models"],
                    "additionalProperties": False,
                },
                "token_based_pricing": {
                    "description": (
                        "Whether an agent's tokens bill to the organization at token_markup_bps "
                        "over list price. False means the pricing units include them."
                    ),
                    "type": "boolean",
                },
                "token_markup_bps": {
                    "description": "What a token-priced agent's tokens bill at over list price, in basis points (1500 is 15%).",
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 10000,
                },
                "pricing": {
                    "description": "What Canvas charges, in the order the catalog lists it. Leave it out for a plugin with no charge.",
                    "type": "array",
                    "minItems": 1,
                    "maxItems": 10,
                    "items": {"$ref": "#/$defs/catalog_pricing_component"},
                },
                "vendors": {
                    "description": "The third parties the plugin depends on, and who holds the account with each.",
                    "type": "array",
                    "minItems": 1,
                    "maxItems": 10,
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"$ref": "#/$defs/catalog_text", "maxLength": 64},
                            "relationship": {
                                "description": "'canvas_managed': Canvas sets up the account. 'self_managed': the customer does.",
                                "enum": ["canvas_managed", "self_managed"],
                            },
                            "additional_fees": {
                                "description": "Whether the vendor bills the customer directly for its own fees, apart from what Canvas charges.",
                                "type": "boolean",
                            },
                        },
                        "required": ["name", "relationship", "additional_fees"],
                        "additionalProperties": False,
                    },
                },
                "setup_instructions": {
                    "description": "Path inside the package folder to the file Studio's agent reads when an organization installs the plugin.",
                    "$ref": "#/$defs/catalog_path",
                },
                "icon": {
                    "description": "Path inside the package folder to the image shown beside the title on the plugin's card. Ends in .png, .jpg, .jpeg or .webp, in lowercase.",
                    "type": "string",
                    "pattern": r"^(?!/)(?!.*\.\.)[^\\]+\.(?:png|jpe?g|webp)$",
                },
                "video": {
                    "description": "The video the plugin's page plays in its screenshot row, first, named by its slug in the Canvas video library, which also holds its poster.",
                    "type": "object",
                    "properties": {
                        "library": {
                            "description": "The video's slug in the Canvas video library, such as chart-chat: lowercase letters and digits joined by single hyphens.",
                            "type": "string",
                            "pattern": LIBRARY_SLUG,
                            "maxLength": 64,
                        },
                        "caption": {"type": "string", "maxLength": 40},
                    },
                    "required": ["library"],
                    "additionalProperties": False,
                },
                "setup_guide": {
                    "description": "Path inside the package folder to a markdown file describing setup for the person deciding whether to install the plugin. 'setup_instructions' is the Studio agent's file; this is the reader's.",
                    "$ref": "#/$defs/catalog_path",
                },
                "release_notes": {
                    "description": "What changed in this plugin_version.",
                    "type": "object",
                    "properties": {
                        "kind": {"enum": ["fix", "performance", "breaking"]},
                        "title": {"$ref": "#/$defs/catalog_text"},
                        "body": {"type": "string"},
                    },
                    "required": ["kind", "title"],
                    "additionalProperties": False,
                },
            },
            "required": ["title", "category", "surfaces"],
            "additionalProperties": False,
            "allOf": [
                {
                    "description": "An agent states its boundary; a deterministic plugin has none.",
                    "if": {"properties": {"kind": {"const": "agent"}}, "required": ["kind"]},
                    "then": {"required": ["agent"]},
                    "else": {"not": {"required": ["agent"]}},
                },
                {
                    "description": "An agent says how its tokens bill; a deterministic plugin calls no model.",
                    "if": {"properties": {"kind": {"const": "agent"}}, "required": ["kind"]},
                    "then": {"required": ["token_based_pricing"]},
                    "else": {
                        "not": {
                            "anyOf": [
                                {"required": ["token_based_pricing"]},
                                {"required": ["token_markup_bps"]},
                            ]
                        }
                    },
                },
                {
                    "description": "Token pricing needs a markup; tokens included need a priced unit to be included in.",
                    "if": {
                        "properties": {"token_based_pricing": {"const": True}},
                        "required": ["token_based_pricing"],
                    },
                    "then": {"required": ["token_markup_bps"]},
                    "else": {
                        "not": {"required": ["token_markup_bps"]},
                        "if": {"required": ["token_based_pricing"]},
                        "then": {"required": ["pricing"]},
                    },
                },
            ],
        },
        "studio": {
            "type": "object",
            "description": (
                "Which Studio project types this plugin may have and which one it has now. "
                "Canvas Platform checks the same rules when the plugin is pushed."
            ),
            "additionalProperties": False,
            "required": ["eligible", "current"],
            "properties": {
                "eligible": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["configure_and_install", "build"],
                    "properties": {
                        "configure_and_install": {"type": "boolean"},
                        "build": {"type": "boolean"},
                    },
                },
                "current": {"enum": ["configure_and_install", "build"]},
            },
            "allOf": [
                {
                    "description": "current 'build' names a type eligible sets true.",
                    "if": {"properties": {"current": {"const": "build"}}},
                    "then": {
                        "properties": {"eligible": {"properties": {"build": {"const": True}}}}
                    },
                },
                {
                    "description": "current 'configure_and_install' names a type eligible sets true.",
                    "if": {"properties": {"current": {"const": "configure_and_install"}}},
                    "then": {
                        "properties": {
                            "eligible": {"properties": {"configure_and_install": {"const": True}}}
                        }
                    },
                },
            ],
        },
        "catalog_pricing_component": {
            "description": (
                "One unit Canvas charges for, in the singular, and its price as a string of US "
                "dollars with at most four decimal places. Tokens are not a unit: an agent's "
                "token_based_pricing says how they bill. A unit appears once, matched without "
                "regard to case, which Platform checks at push."
            ),
            "type": "object",
            "properties": {
                "unit": {
                    "$ref": "#/$defs/catalog_text",
                    "maxLength": 40,
                    "not": {"pattern": r"^\s*[Tt][Oo][Kk][Ee][Nn][Ss]?\s*$"},
                },
                "price_per_unit": {"type": "string", "pattern": r"^\d{1,8}(\.\d{1,4})?$"},
            },
            "required": ["unit", "price_per_unit"],
            "additionalProperties": False,
        },
        "catalog_text": {
            "description": "Text with at least one character that is not whitespace.",
            "type": "string",
            "pattern": r"\S",
        },
        "catalog_path": {
            "description": "A path inside the package folder: no leading '/', no '..' anywhere, no backslash.",
            "type": "string",
            "pattern": r"^(?!/)(?!.*\.\.)[^\\]+$",
        },
    },
}
