-- Generato da tools/sheets/build_sheet.py per arithmetic-combinator: non modificare a mano.
return {
  north = {
    color = {
      filename = "__industrial-reskin__/graphics/entity/arithmetic-combinator/arithmetic-combinator-north.png",
      priority = "high",
      width = 60,
      height = 141,
      shift = {0.003125, -0.123438},
      scale = 0.5,
      frame_count = 1,
      line_length = 1,
    },
    shadow = {
      filename = "__industrial-reskin__/graphics/entity/arithmetic-combinator/arithmetic-combinator-north-shadow.png",
      priority = "high",
      width = 99,
      height = 126,
      shift = {0.339063, 0.009375},
      scale = 0.5,
      draw_as_shadow = true,
      frame_count = 1,
      line_length = 1,
    },
  },
  north_led = {
    glow = {
      filename = "__industrial-reskin__/graphics/entity/arithmetic-combinator/arithmetic-combinator-north_led-glow.png",
      priority = "high",
      width = 10,
      height = 10,
      shift = {0.3, -0.0375},
      scale = 0.5,
      draw_as_glow = true,
      blend_mode = "additive",
      frame_count = 1,
      line_length = 1,
    },
  },
  east = {
    color = {
      filename = "__industrial-reskin__/graphics/entity/arithmetic-combinator/arithmetic-combinator-east.png",
      priority = "high",
      width = 124,
      height = 79,
      shift = {0.003125, -0.154688},
      scale = 0.5,
      frame_count = 1,
      line_length = 1,
    },
    shadow = {
      filename = "__industrial-reskin__/graphics/entity/arithmetic-combinator/arithmetic-combinator-east-shadow.png",
      priority = "high",
      width = 160,
      height = 62,
      shift = {0.315625, 0.025},
      scale = 0.5,
      draw_as_shadow = true,
      frame_count = 1,
      line_length = 1,
    },
  },
  east_led = {
    glow = {
      filename = "__industrial-reskin__/graphics/entity/arithmetic-combinator/arithmetic-combinator-east_led-glow.png",
      priority = "high",
      width = 10,
      height = 10,
      shift = {0.3, -0.0375},
      scale = 0.5,
      draw_as_glow = true,
      blend_mode = "additive",
      frame_count = 1,
      line_length = 1,
    },
  },
  south = {
    color = {
      filename = "__industrial-reskin__/graphics/entity/arithmetic-combinator/arithmetic-combinator-south.png",
      priority = "high",
      width = 60,
      height = 141,
      shift = {0.003125, -0.123438},
      scale = 0.5,
      frame_count = 1,
      line_length = 1,
    },
    shadow = {
      filename = "__industrial-reskin__/graphics/entity/arithmetic-combinator/arithmetic-combinator-south-shadow.png",
      priority = "high",
      width = 99,
      height = 126,
      shift = {0.339063, 0.009375},
      scale = 0.5,
      draw_as_shadow = true,
      frame_count = 1,
      line_length = 1,
    },
  },
  south_led = {
    glow = {
      filename = "__industrial-reskin__/graphics/entity/arithmetic-combinator/arithmetic-combinator-south_led-glow.png",
      priority = "high",
      width = 10,
      height = 10,
      shift = {0.3, -0.0375},
      scale = 0.5,
      draw_as_glow = true,
      blend_mode = "additive",
      frame_count = 1,
      line_length = 1,
    },
  },
  west = {
    color = {
      filename = "__industrial-reskin__/graphics/entity/arithmetic-combinator/arithmetic-combinator-west.png",
      priority = "high",
      width = 124,
      height = 79,
      shift = {0.003125, -0.154688},
      scale = 0.5,
      frame_count = 1,
      line_length = 1,
    },
    shadow = {
      filename = "__industrial-reskin__/graphics/entity/arithmetic-combinator/arithmetic-combinator-west-shadow.png",
      priority = "high",
      width = 160,
      height = 62,
      shift = {0.315625, 0.025},
      scale = 0.5,
      draw_as_shadow = true,
      frame_count = 1,
      line_length = 1,
    },
  },
  west_led = {
    glow = {
      filename = "__industrial-reskin__/graphics/entity/arithmetic-combinator/arithmetic-combinator-west_led-glow.png",
      priority = "high",
      width = 10,
      height = 10,
      shift = {0.3, -0.0375},
      scale = 0.5,
      draw_as_glow = true,
      blend_mode = "additive",
      frame_count = 1,
      line_length = 1,
    },
  },
  points = {
    north = {
      output = {
        wire = {
          red = {-0.24, -1.14},
          green = {0.24, -1.14},
        },
        shadow = {
          red = {0.21, -0.79},
          green = {0.69, -0.79},
        },
      },
      input = {
        wire = {
          red = {-0.24, 0.22},
          green = {0.24, 0.22},
        },
        shadow = {
          red = {0.21, 0.57},
          green = {0.69, 0.57},
        },
      },
    },
    east = {
      output = {
        wire = {
          red = {0.68, -0.7},
          green = {0.68, -0.22},
        },
        shadow = {
          red = {1.13, -0.35},
          green = {1.13, 0.13},
        },
      },
      input = {
        wire = {
          red = {-0.68, -0.7},
          green = {-0.68, -0.22},
        },
        shadow = {
          red = {-0.23, -0.35},
          green = {-0.23, 0.13},
        },
      },
    },
    south = {
      output = {
        wire = {
          red = {0.24, 0.22},
          green = {-0.24, 0.22},
        },
        shadow = {
          red = {0.69, 0.57},
          green = {0.21, 0.57},
        },
      },
      input = {
        wire = {
          red = {0.24, -1.14},
          green = {-0.24, -1.14},
        },
        shadow = {
          red = {0.69, -0.79},
          green = {0.21, -0.79},
        },
      },
    },
    west = {
      output = {
        wire = {
          red = {-0.68, -0.22},
          green = {-0.68, -0.7},
        },
        shadow = {
          red = {-0.23, 0.13},
          green = {-0.23, -0.35},
        },
      },
      input = {
        wire = {
          red = {0.68, -0.22},
          green = {0.68, -0.7},
        },
        shadow = {
          red = {1.13, 0.13},
          green = {1.13, -0.35},
        },
      },
    },
  },
  icon = {
    filename = "__industrial-reskin__/graphics/icons/arithmetic-combinator.png",
    size = 64,
  },
}
