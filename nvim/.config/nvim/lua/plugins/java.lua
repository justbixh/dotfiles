-- Extends LazyVim's lang.java extra (nvim-jdtls) with import settings.
return {
  {
    "mfussenegger/nvim-jdtls",
    keys = {
      {
        "<leader>cH",
        function()
          Snacks.win({
            file = vim.fn.stdpath("config") .. "/java-cheatsheet.md",
            width = 0.6,
            height = 0.8,
            border = "rounded",
            title = " Java cheatsheet ",
            ft = "markdown",
            bo = { modifiable = false },
            keys = { q = "close" },
          })
        end,
        ft = "java",
        desc = "Java Cheatsheet",
      },
    },
    opts = {
      jdtls = {
        settings = {
          java = {
            completion = {
              importOrder = { "java", "javax", "com", "org" },
            },
            sources = {
              organizeImports = {
                starThreshold = 9999, -- never collapse into wildcard imports
                staticStarThreshold = 9999,
              },
            },
          },
        },
      },
    },
  },
}
