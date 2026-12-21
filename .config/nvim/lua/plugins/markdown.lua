return {
  "delphinus/md-render.nvim",
  version = "*",
  dependencies = {
    { "nvim-tree/nvim-web-devicons", version = "*" }, -- optional: file type icons in code blocks
    { "delphinus/budoux.lua", version = "*" }, -- optional: CJK phrase-level line breaking
  },
  keys = {
    {
      "<leader>mp",
      function()
        require("md-render.preview").show({ max_width = math.floor(vim.o.columns * 0.8) - 2 })
      end,
      desc = "Markdown preview (toggle)",
    },
    {
      "<leader>mt",
      function()
        require("md-render.preview").show_tab({ max_width = vim.o.columns })
      end,
      desc = "Markdown preview in tab (toggle)",
    },
  },
}
