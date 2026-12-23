-- jdtls 1.64+ needs Java 25+ to run; shell JAVA_HOME is sdkman Java 21, so launch it on brew's openjdk.
-- Projects still build with whatever JDK their pom/gradle asks for. See docs/nvim-java.md.
local brew_jdk = "/opt/homebrew/opt/openjdk/libexec/openjdk.jdk/Contents/Home"

return {
  {
    "mfussenegger/nvim-jdtls",
    opts = function(_, opts)
      if vim.uv.fs_stat(brew_jdk) then -- macOS only; elsewhere jdtls runs on JAVA_HOME
        opts.cmd = vim.list_extend({ "env", "JAVA_HOME=" .. brew_jdk }, opts.cmd)
      end
    end,
  },
  -- shortcut: jdtls comes from brew because Mason's download link is dead (404); drop this block once `:MasonInstall jdtls` works.
  { "neovim/nvim-lspconfig", opts = { servers = { jdtls = { mason = false } } } },
}
