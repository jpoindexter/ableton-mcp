{
	"patcher": {
		"fileversion": 1,
		"appversion": {
			"major": 8,
			"minor": 5,
			"revision": 0,
			"architecture": "x64",
			"modernui": 1
		},
		"classnamespace": "box",
		"rect": [100, 100, 600, 600],
		"openrect": [0.0, 0.0, 300.0, 450.0],
		"bglocked": 0,
		"openinpresentation": 1,
		"default_fontsize": 10.0,
		"default_fontface": 0,
		"default_fontname": "Arial",
		"gridonopen": 1,
		"gridsize": [8.0, 8.0],
		"gridsnaponopen": 1,
		"objectsnaponopen": 1,
		"statusbarvisible": 2,
		"toolbarvisible": 1,
		"lefttoolbarpinned": 0,
		"toptoolbarpinned": 0,
		"righttoolbarpinned": 0,
		"bottomtoolbarpinned": 0,
		"toolbars_unpinned_last_save": 0,
		"tallnewobj": 0,
		"boxanimatetime": 200,
		"enablehscroll": 1,
		"enablevscroll": 1,
		"devicewidth": 300.0,
		"description": "AbletonMCP - AI Music Assistant",
		"digest": "",
		"tags": "",
		"style": "",
		"subpatcher_template": "",
		"boxes": [
			{
  "box": {
    "id": "settings",
    "maxclass": "newobj",
    "patching_rect": [
      15,
      602,
      105,
      20
    ],
    "patcher": {
      "fileversion": 1,
      "rect": [
        200,
        200,
        415,
        250
      ],
      "openrect": [
        200,
        200,
        415,
        250
      ],
      "openinpresentation": 1,
      "boxes": [
        {
          "box": {
            "id": "in",
            "maxclass": "inlet",
            "patching_rect": [
              5,
              230,
              25,
              20
            ]
          }
        },
        {
          "box": {
            "id": "out",
            "maxclass": "outlet",
            "patching_rect": [
              360,
              410,
              25,
              20
            ]
          }
        },
        {
          "box": {
            "id": "rx",
            "maxclass": "newobj",
            "patching_rect": [
              5,
              260,
              345,
              20
            ],
            "text": "route endpoint searchreset reasonmenu reasonvisible status localmatches apimode"
          }
        },
        {
          "box": {
            "id": "heading",
            "maxclass": "comment",
            "patching_rect": [
              12,
              8,
              325,
              20
            ],
            "fontsize": 15,
            "fontface": 1,
            "text": "Connection settings",
            "presentation": 1,
            "presentation_rect": [
              12,
              8,
              325,
              20
            ]
          }
        },
        {
          "box": {
            "id": "url-label",
            "maxclass": "comment",
            "patching_rect": [
              12,
              38,
              86,
              20
            ],
            "text": "Server URL",
            "presentation": 1,
            "presentation_rect": [
              12,
              38,
              86,
              20
            ]
          }
        },
        {
          "box": {
            "id": "url",
            "maxclass": "textedit",
            "patching_rect": [
              100,
              38,
              245,
              21
            ],
            "keymode": 1,
            "presentation": 1,
            "presentation_rect": [
              100,
              38,
              245,
              21
            ]
          }
        },
        {
          "box": {
            "id": "addrset",
            "maxclass": "newobj",
            "patching_rect": [
              100,
              250,
              80,
              20
            ],
            "text": "prepend set"
          }
        },
        {
          "box": {
            "id": "apply",
            "maxclass": "textbutton",
            "patching_rect": [
              350,
              38,
              48,
              21
            ],
            "text": "Apply",
            "presentation": 1,
            "presentation_rect": [
              350,
              38,
              48,
              21
            ]
          }
        },
        {
          "box": {
            "id": "addrtext",
            "maxclass": "newobj",
            "patching_rect": [
              20,
              300,
              65,
              20
            ],
            "text": "route text"
          }
        },
        {
          "box": {
            "id": "addr",
            "maxclass": "newobj",
            "patching_rect": [
              20,
              327,
              125,
              20
            ],
            "text": "prepend localEndpoint"
          }
        },
        {
          "box": {
            "id": "search-label",
            "maxclass": "comment",
            "patching_rect": [
              12,
              73,
              86,
              20
            ],
            "text": "Filter models",
            "presentation": 1,
            "presentation_rect": [
              12,
              73,
              86,
              20
            ]
          }
        },
        {
          "box": {
            "id": "filter",
            "maxclass": "textedit",
            "patching_rect": [
              100,
              73,
              245,
              21
            ],
            "keymode": 1,
            "presentation": 1,
            "presentation_rect": [
              100,
              73,
              245,
              21
            ]
          }
        },
        {
          "box": {
            "id": "find",
            "maxclass": "textbutton",
            "patching_rect": [
              350,
              73,
              48,
              21
            ],
            "text": "Filter",
            "presentation": 1,
            "presentation_rect": [
              350,
              73,
              48,
              21
            ]
          }
        },
        {
          "box": {
            "id": "filtertext",
            "maxclass": "newobj",
            "patching_rect": [
              155,
              300,
              65,
              20
            ],
            "text": "route text"
          }
        },
        {
          "box": {
            "id": "search",
            "maxclass": "newobj",
            "patching_rect": [
              155,
              327,
              125,
              20
            ],
            "text": "prepend localSearch"
          }
        },
        {
          "box": {
            "id": "model-label",
            "maxclass": "comment",
            "patching_rect": [
              12,
              103,
              86,
              20
            ],
            "text": "Model",
            "presentation": 1,
            "presentation_rect": [
              12,
              103,
              86,
              20
            ]
          }
        },
        {
          "box": {
            "id": "model",
            "maxclass": "umenu",
            "patching_rect": [
              100,
              103,
              298,
              21
            ],
            "items": [
              "Choose model"
            ],
            "presentation": 1,
            "presentation_rect": [
              100,
              103,
              298,
              21
            ]
          }
        },
        {
          "box": {
            "id": "choose",
            "maxclass": "newobj",
            "patching_rect": [
              285,
              327,
              115,
              20
            ],
            "text": "prepend localChoose"
          }
        },
        {
          "box": {
            "id": "reason",
            "maxclass": "umenu",
            "patching_rect": [
              100,
              133,
              145,
              21
            ],
            "varname": "reason",
            "hidden": 1,
            "presentation": 1,
            "presentation_rect": [
              100,
              133,
              145,
              21
            ]
          }
        },
        {
          "box": {
            "id": "reason-label",
            "maxclass": "comment",
            "patching_rect": [
              12,
              133,
              82,
              20
            ],
            "varname": "reason_label",
            "hidden": 1,
            "text": "Reasoning",
            "presentation": 1,
            "presentation_rect": [
              12,
              133,
              82,
              20
            ]
          }
        },
        {
          "box": {
            "id": "reasonmsg",
            "maxclass": "newobj",
            "patching_rect": [
              225,
              280,
              120,
              20
            ],
            "text": "prepend localReason"
          }
        },
        {
          "box": {
            "id": "vis",
            "maxclass": "newobj",
            "patching_rect": [
              35,
              370,
              50,
              20
            ],
            "text": "sel 0 1"
          }
        },
        {
          "box": {
            "id": "hide",
            "maxclass": "message",
            "patching_rect": [
              100,
              365,
              200,
              20
            ],
            "text": "script hide reason, script hide reason_label"
          }
        },
        {
          "box": {
            "id": "show",
            "maxclass": "message",
            "patching_rect": [
              100,
              388,
              200,
              20
            ],
            "text": "script show reason, script show reason_label"
          }
        },
        {
          "box": {
            "id": "layout",
            "maxclass": "newobj",
            "patching_rect": [
              300,
              365,
              75,
              20
            ],
            "text": "thispatcher"
          }
        },
        {
          "box": {
            "id": "status",
            "maxclass": "comment",
            "patching_rect": [
              12,
              167,
              385,
              30
            ],
            "text": "Choose a connection on the device.",
            "presentation": 1,
            "presentation_rect": [
              12,
              195,
              388,
              45
            ]
          }
        },
        {
          "box": {
            "id": "statusset",
            "maxclass": "newobj",
            "patching_rect": [
              285,
              250,
              80,
              20
            ],
            "text": "prepend set"
          }
        },
        {
          "box": {
            "id": "manage",
            "maxclass": "textbutton",
            "patching_rect": [
              100,
              135,
              105,
              22
            ],
            "varname": "manage_key",
            "text": "Manage key…",
            "presentation": 1,
            "presentation_rect": [
              100,
              135,
              105,
              22
            ]
          }
        },
        {
          "box": {
            "id": "manage-msg",
            "maxclass": "message",
            "patching_rect": [
              450,
              410,
              95,
              20
            ],
            "text": "apiKeyDialog"
          }
        },
        {
          "box": {
            "id": "manual-label",
            "maxclass": "comment",
            "patching_rect": [
              12,
              165,
              83,
              20
            ],
            "varname": "manual_label",
            "text": "Manual ID",
            "presentation": 1,
            "presentation_rect": [
              12,
              165,
              83,
              20
            ]
          }
        },
        {
          "box": {
            "id": "manual",
            "maxclass": "textedit",
            "patching_rect": [
              100,
              165,
              245,
              21
            ],
            "varname": "manual_id",
            "parameter_enable": 0,
            "keymode": 1,
            "text": "",
            "presentation": 1,
            "presentation_rect": [
              100,
              165,
              245,
              21
            ]
          }
        },
        {
          "box": {
            "id": "use",
            "maxclass": "textbutton",
            "patching_rect": [
              350,
              165,
              48,
              21
            ],
            "varname": "use_manual",
            "text": "Use ID",
            "presentation": 1,
            "presentation_rect": [
              350,
              165,
              48,
              21
            ]
          }
        },
        {
          "box": {
            "id": "manualtext",
            "maxclass": "newobj",
            "patching_rect": [
              440,
              490,
              80,
              20
            ],
            "text": "route text"
          }
        },
        {
          "box": {
            "id": "manualmsg",
            "maxclass": "newobj",
            "patching_rect": [
              440,
              520,
              120,
              20
            ],
            "text": "prepend apiManual"
          }
        },
        {
          "box": {
            "id": "apivis",
            "maxclass": "newobj",
            "patching_rect": [
              445,
              550,
              60,
              20
            ],
            "text": "sel 0 1"
          }
        },
        {
          "box": {
            "id": "api-hide",
            "maxclass": "message",
            "patching_rect": [
              445,
              580,
              400,
              20
            ],
            "text": "script hide manage_key, script hide manual_label, script hide manual_id, script hide use_manual"
          }
        },
        {
          "box": {
            "id": "api-show",
            "maxclass": "message",
            "patching_rect": [
              445,
              605,
              400,
              20
            ],
            "text": "script show manage_key, script show manual_label, script show manual_id, script show use_manual"
          }
        }
      ],
      "lines": [
        {
          "patchline": {
            "source": [
              "in",
              0
            ],
            "destination": [
              "rx",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "rx",
              0
            ],
            "destination": [
              "addrset",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "addrset",
              0
            ],
            "destination": [
              "url",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "apply",
              0
            ],
            "destination": [
              "url",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "url",
              0
            ],
            "destination": [
              "addrtext",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "addrtext",
              0
            ],
            "destination": [
              "addr",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "addr",
              0
            ],
            "destination": [
              "out",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "rx",
              1
            ],
            "destination": [
              "filter",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "find",
              0
            ],
            "destination": [
              "filter",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "filter",
              0
            ],
            "destination": [
              "filtertext",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "filtertext",
              0
            ],
            "destination": [
              "search",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "search",
              0
            ],
            "destination": [
              "out",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "rx",
              5
            ],
            "destination": [
              "model",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "model",
              1
            ],
            "destination": [
              "choose",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "choose",
              0
            ],
            "destination": [
              "out",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "rx",
              2
            ],
            "destination": [
              "reason",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "reason",
              1
            ],
            "destination": [
              "reasonmsg",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "reasonmsg",
              0
            ],
            "destination": [
              "out",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "rx",
              3
            ],
            "destination": [
              "vis",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "vis",
              0
            ],
            "destination": [
              "hide",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "hide",
              0
            ],
            "destination": [
              "layout",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "vis",
              1
            ],
            "destination": [
              "show",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "show",
              0
            ],
            "destination": [
              "layout",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "rx",
              4
            ],
            "destination": [
              "statusset",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "statusset",
              0
            ],
            "destination": [
              "status",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "manage",
              0
            ],
            "destination": [
              "manage-msg",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "manage-msg",
              0
            ],
            "destination": [
              "out",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "use",
              0
            ],
            "destination": [
              "manual",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "manual",
              0
            ],
            "destination": [
              "manualtext",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "manualtext",
              0
            ],
            "destination": [
              "manualmsg",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "manualmsg",
              0
            ],
            "destination": [
              "out",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "rx",
              1
            ],
            "destination": [
              "manual",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "rx",
              6
            ],
            "destination": [
              "apivis",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "apivis",
              0
            ],
            "destination": [
              "api-hide",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "api-hide",
              0
            ],
            "destination": [
              "layout",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "apivis",
              1
            ],
            "destination": [
              "api-show",
              0
            ]
          }
        },
        {
          "patchline": {
            "source": [
              "api-show",
              0
            ],
            "destination": [
              "layout",
              0
            ]
          }
        }
      ]
    },
    "text": "p Connection"
  }
},
			{"box": {"id": "open", "maxclass": "textbutton", "patching_rect": [5, 2, 94, 18], "text": "Connection…", "presentation": 1, "presentation_rect": [5, 2, 94, 18]}},
			{"box": {"id": "front", "maxclass": "message", "patching_rect": [25, 575, 35, 18], "text": "open"}},
			{"box": {"id": "pc", "maxclass": "newobj", "patching_rect": [68, 575, 55, 18], "text": "pcontrol"}},
			{"box": {"id": "refreshmsg", "maxclass": "message", "patching_rect": [135, 575, 80, 18], "text": "localRefresh"}},
			{"box": {"id": "catalog", "maxclass": "umenu", "patching_rect": [78, 22, 157, 18], "varname": "local_models", "items": ["Choose model"], "fontsize": 10, "presentation": 1, "presentation_rect": [78, 22, 157, 18]}},
			{"box": {"id": "refresh", "maxclass": "textbutton", "patching_rect": [238, 22, 55, 18], "varname": "local_refresh", "text": "Refresh", "presentation": 1, "presentation_rect": [238, 22, 55, 18]}},
			{"box": {"id": "choice", "maxclass": "newobj", "patching_rect": [230, 575, 115, 18], "text": "prepend localChoose"}},
			{"box": {"id": "ui", "maxclass": "newobj", "patching_rect": [235, 605, 130, 20], "text": "route localmenu layout billing syncProvider"}},
			{"box": {"id": "layouts", "maxclass": "newobj", "patching_rect": [235, 635, 110, 20], "text": "sel local plan api"}},
			{"box": {"id": "layout-local", "maxclass": "message", "patching_rect": [350, 635, 400, 20], "text": "script show local_models, script show local_refresh, script hide api_bill"}},
			{"box": {"id": "layout-plan", "maxclass": "message", "patching_rect": [350, 660, 400, 20], "text": "script hide local_models, script hide local_refresh, script hide api_bill"}},
			{"box": {"id": "layout-api", "maxclass": "message", "patching_rect": [350, 685, 400, 20], "text": "script show local_models, script show local_refresh, script show api_bill"}},
			{"box": {"id": "plan-layout", "maxclass": "newobj", "text": "thispatcher", "patching_rect": [340, 550, 100, 18]}},
			{"box": {"id": "plan", "maxclass": "textbutton", "text": "ChatGPT plan…", "presentation": 1, "parameter_enable": 0, "patching_rect": [102, 440, 101, 18], "presentation_rect": [102, 2, 101, 18]}},
			{"box": {"id": "plan-cmd", "maxclass": "message", "text": "planSettings", "patching_rect": [102, 465, 101, 18]}},
			{"box": {"id": "tempo", "maxclass": "textbutton", "text": "Plan tempo", "presentation": 1, "parameter_enable": 0, "patching_rect": [207, 440, 86, 18], "presentation_rect": [207, 2, 86, 18]}},
			{"box": {"id": "tempo-cmd", "maxclass": "message", "text": "planTempo", "patching_rect": [207, 465, 86, 18]}},
			{"box": {"id": "plan-select", "maxclass": "message", "text": "4", "patching_rect": [210, 490, 30, 18]}},
			{
				"box": {
					"id": "obj-title",
					"hidden": 1,
					"maxclass": "comment",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [15.0, 10.0, 200.0, 18.0],
					"presentation": 1,
					"presentation_rect": [5.0, 2.0, 150.0, 18.0],
					"text": "AbletonMCP",
					"fontface": 1,
					"fontsize": 11.0
				}
			},
			{"box": {"id": "obj-provider-menu", "maxclass": "umenu", "numinlets": 1, "numoutlets": 3, "outlettype": ["int", "", ""], "parameter_enable": 1, "patching_rect": [15.0, 35.0, 90.0, 20.0], "presentation": 1, "presentation_rect": [5.0, 22.0, 70.0, 18.0], "fontsize": 10.0, "items": ["ollama", ",", "OpenAI API", ",", "Anthropic API", ",", "Groq API", ",", "chatgpt", ",", "LM Studio", ",", "Bionic", ",", "Local API", ",", "Compatible API"], "saved_attribute_attributes": {"valueof": {"parameter_longname": "Provider", "parameter_shortname": "Provider", "parameter_type": 3, "parameter_initial_enable": 1, "parameter_initial": [0]}}}},
			{
				"box": {
					"id": "obj-prompt-input",
					"maxclass": "textedit",
					"numinlets": 1,
					"numoutlets": 4,
					"outlettype": ["", "int", "", ""],
					"parameter_enable": 1,
					"patching_rect": [15.0, 65.0, 280.0, 40.0],
					"presentation": 1,
					"presentation_rect": [5.0, 42.0, 250.0, 40.0],
					"fontsize": 10.0,
					"text": "",
					"lines": 2,
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Prompt",
							"parameter_shortname": "Prompt",
							"parameter_type": 3
						}
					}
				}
			},
			{
				"box": {
					"id": "obj-send-button",
					"maxclass": "textbutton",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": ["", "", "int"],
					"parameter_enable": 1,
					"patching_rect": [15.0, 115.0, 50.0, 20.0],
					"presentation": 1,
					"presentation_rect": [258.0, 42.0, 35.0, 18.0],
					"text": "Send",
					"fontsize": 10.0,
					"fontface": 1,
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Send",
							"parameter_shortname": "Send",
							"parameter_type": 3
						}
					}
				}
			},
			{
				"box": {
					"id": "obj-clear-button",
					"maxclass": "textbutton",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": ["", "", "int"],
					"parameter_enable": 1,
					"patching_rect": [75.0, 115.0, 50.0, 20.0],
					"presentation": 1,
					"presentation_rect": [258.0, 63.0, 35.0, 18.0],
					"text": "Clr",
					"fontsize": 10.0,
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Clear",
							"parameter_shortname": "Clear",
							"parameter_type": 3
						}
					}
				}
			},
			{
				"box": {
					"id": "obj-status",
					"maxclass": "comment",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [140.0, 115.0, 100.0, 18.0],
					"presentation": 1,
					"presentation_rect": [5.0, 84.0, 288.0, 18.0],
					"text": "Starting",
					"fontsize": 10.0,
					"textcolor": [0.2, 0.7, 0.3, 1.0]
				}
			},
			{"box": {"id": "obj-response-output", "maxclass": "textedit", "numinlets": 1, "numoutlets": 4, "outlettype": ["", "int", "", ""], "patching_rect": [15.0, 145.0, 280.0, 80.0], "presentation": 1, "presentation_rect": [5.0, 100.0, 288.0, 48], "readonly": 1, "fontsize": 9.0, "text": "", "lines": 4}},
			{
				"box": {
					"id": "obj-node-script",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": ["", ""],
					"patching_rect": [15.0, 280.0, 150.0, 20.0],
					"saved_object_attributes": {"autostart": 1},
					"text": "node.script abletonmcp-node.js @autostart 1"
				}
			},
			{
				"box": {
					"id": "obj-route-response",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 3,
					"outlettype": ["", "", ""],
					"patching_rect": [15.0, 310.0, 150.0, 20.0],
					"text": "route response status"
				}
			},
			{
				"box": {
					"id": "obj-display-response",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [15.0, 340.0, 90.0, 20.0],
					"text": "prepend set"
				}
			},
			{
				"box": {
					"id": "obj-display-status",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [120.0, 340.0, 90.0, 20.0],
					"text": "prepend set"
				}
			},
			{
				"box": {
					"id": "obj-route-prompt",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": ["", ""],
					"patching_rect": [15.0, 220.0, 80.0, 20.0],
					"text": "route text"
				}
			},
			{
				"box": {
					"id": "obj-prepend-chat",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [15.0, 250.0, 80.0, 20.0],
					"text": "prepend chat"
				}
			},
			{
				"box": {
					"id": "obj-prepend-provider",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [200.0, 250.0, 110.0, 20.0],
					"text": "prepend setProvider"
				}
			},
			{
				"box": {
					"id": "obj-clear-msg",
					"maxclass": "message",
					"numinlets": 2,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [75.0, 140.0, 80.0, 20.0],
					"text": "clearHistory"
				}
			},
			{
				"box": {
					"id": "obj-live-api",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"outlettype": [""],
					"patching_rect": [300.0, 280.0, 90.0, 20.0],
					"text": "live.thisdevice"
				}
			},
			{
				"box": {
					"id": "obj-plugin-in",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 2,
					"outlettype": ["signal", "signal"],
					"patching_rect": [300.0, 350.0, 55.0, 20.0],
					"text": "plugin~"
				}
			},
			{
				"box": {
					"id": "obj-plugin-out",
					"maxclass": "newobj",
					"numinlets": 2,
					"numoutlets": 0,
					"patching_rect": [300.0, 380.0, 65.0, 20.0],
					"text": "plugout~"
				}
			},
			{"box": {"id": "billing", "maxclass": "comment", "patching_rect": [5, 148, 290, 18], "varname": "api_bill", "fontsize": 9, "text": "", "presentation": 1, "presentation_rect": [5, 148, 290, 18]}},
			{"box": {"id": "billset", "maxclass": "newobj", "patching_rect": [300, 700, 95, 20], "text": "prepend set"}}
		],
		"lines": [
			{"patchline":{"source":["ui",3],"destination":["obj-provider-menu",0]}},
			{"patchline": {"source": ["open", 0], "destination": ["front", 0]}},
			{"patchline": {"source": ["front", 0], "destination": ["pc", 0]}},
			{"patchline": {"source": ["pc", 0], "destination": ["settings", 0]}},
			{"patchline": {"source": ["open", 0], "destination": ["refreshmsg", 0]}},
			{"patchline": {"source": ["refreshmsg", 0], "destination": ["obj-node-script", 0]}},
			{"patchline": {"source": ["settings", 0], "destination": ["obj-node-script", 0]}},
			{"patchline": {"source": ["obj-node-script", 0], "destination": ["settings", 0]}},
			{"patchline": {"source": ["refresh", 0], "destination": ["refreshmsg", 0]}},
			{"patchline": {"source": ["catalog", 1], "destination": ["choice", 0]}},
			{"patchline": {"source": ["choice", 0], "destination": ["obj-node-script", 0]}},
			{"patchline": {"source": ["obj-node-script", 0], "destination": ["ui", 0]}},
			{"patchline": {"source": ["ui", 0], "destination": ["catalog", 0]}},
			{"patchline": {"source": ["ui", 1], "destination": ["layouts", 0]}},
			{"patchline": {"source": ["layouts", 0], "destination": ["layout-local", 0]}},
			{"patchline": {"source": ["layout-local", 0], "destination": ["plan-layout", 0]}},
			{"patchline": {"source": ["layouts", 1], "destination": ["layout-plan", 0]}},
			{"patchline": {"source": ["layout-plan", 0], "destination": ["plan-layout", 0]}},
			{"patchline": {"source": ["layouts", 2], "destination": ["layout-api", 0]}},
			{"patchline": {"source": ["layout-api", 0], "destination": ["plan-layout", 0]}},
			{"patchline": {"source": ["plan", 0], "destination": ["plan-cmd", 0]}},
			{"patchline": {"source": ["plan-cmd", 0], "destination": ["obj-node-script", 0]}},
			{"patchline": {"source": ["tempo", 0], "destination": ["tempo-cmd", 0]}},
			{"patchline": {"source": ["tempo-cmd", 0], "destination": ["obj-node-script", 0]}},
			{"patchline": {"source": ["plan", 0], "destination": ["plan-select", 0]}},
			{"patchline": {"source": ["plan-select", 0], "destination": ["obj-provider-menu", 0]}},
			{
				"patchline": {
					"source": ["obj-prompt-input", 0],
					"destination": ["obj-route-prompt", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-route-prompt", 0],
					"destination": ["obj-prepend-chat", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-prepend-chat", 0],
					"destination": ["obj-node-script", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-node-script", 0],
					"destination": ["obj-route-response", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-route-response", 0],
					"destination": ["obj-display-response", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-display-response", 0],
					"destination": ["obj-response-output", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-route-response", 1],
					"destination": ["obj-display-status", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-display-status", 0],
					"destination": ["obj-status", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-provider-menu", 1],
					"destination": ["obj-prepend-provider", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-prepend-provider", 0],
					"destination": ["obj-node-script", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-send-button", 0],
					"destination": ["obj-prompt-input", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-clear-button", 0],
					"destination": ["obj-clear-msg", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-clear-msg", 0],
					"destination": ["obj-node-script", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-plugin-in", 0],
					"destination": ["obj-plugin-out", 0]
				}
			},
			{
				"patchline": {
					"source": ["obj-plugin-in", 1],
					"destination": ["obj-plugin-out", 1]
				}
			},
			{"patchline": {"source": ["ui", 2], "destination": ["billset", 0]}},
			{"patchline": {"source": ["billset", 0], "destination": ["billing", 0]}}
		],
		"dependency_cache": [{"name": "abletonmcp-node.js", "patcherrelativepath": ".", "type": "TEXT", "implicit": 1}],
		"latency": 0,
		"project": {
			"version": 1,
			"creationdate": 3590052493,
			"modificationdate": 3590052493,
			"viewrect": [0.0, 0.0, 300.0, 500.0],
			"autoorganize": 1,
			"hideprojectwindow": 1,
			"showdependencies": 1,
			"autolocalize": 0,
			"contents": {
				"patchers": {},
				"code": {"abletonmcp-node.js": {"kind": "javascript", "local": 1}}
			},
			"layout": {},
			"searchpath": {},
			"detailsvisible": 0,
			"amxdtype": 1633771873,
			"readonly": 0,
			"devpathtype": 0,
			"devpath": ".",
			"sortmode": 0,
			"viewmode": 0
		},
		"autosave": 0
	}
}
