"""Generadores de scripts de autocompletado de shell (`bash`, `zsh`, `powershell`)."""

from __future__ import annotations

from .app_types import APP_TYPE_ORDER
from .ide_profiles import IDE_ORDER
from .mcp_catalog import MCP_ORDER
from .presets import PRESET_ORDER
from .suggestions import format_suggestion

SUPPORTED_SHELLS: tuple[str, ...] = ("bash", "zsh", "powershell")

_SUBCOMMANDS: tuple[str, ...] = (
    "init",
    "list",
    "config",
    "add-spec",
    "add-ide",
    "add-mcp",
    "remove-mcp",
    "sync-mcp",
    "status",
    "doctor",
    "completion",
)

_GLOBAL_FLAGS: tuple[str, ...] = (
    "--help",
    "--version",
    "--ide",
    "--mcp",
    "--type",
    "--preset",
    "--src-dir",
    "--output",
    "--templates-dir",
    "--dry-run",
    "--force",
    "--json",
    "--reset",
    "--no-color",
    "--no-banner",
)


def _render_bash() -> str:
    subcommands = " ".join(_SUBCOMMANDS)
    ides = " ".join((*IDE_ORDER, "all"))
    mcps = " ".join((*MCP_ORDER, "all", "none"))
    app_types = " ".join(APP_TYPE_ORDER)
    presets = " ".join(PRESET_ORDER)
    shells = " ".join(SUPPORTED_SHELLS)
    flags = " ".join(_GLOBAL_FLAGS)
    return f"""# Bash completion for sdd-init / sdd
# Activar con: eval "$(sdd-init completion bash)"
_sdd_init_complete() {{
    local cur prev
    cur="${{COMP_WORDS[COMP_CWORD]}}"
    prev="${{COMP_WORDS[COMP_CWORD-1]}}"

    case "$prev" in
        --ide)
            COMPREPLY=( $(compgen -W "{ides}" -- "$cur") )
            return 0
            ;;
        --mcp)
            COMPREPLY=( $(compgen -W "{mcps}" -- "$cur") )
            return 0
            ;;
        --type)
            COMPREPLY=( $(compgen -W "{app_types}" -- "$cur") )
            return 0
            ;;
        --preset)
            COMPREPLY=( $(compgen -W "{presets}" -- "$cur") )
            return 0
            ;;
        completion)
            COMPREPLY=( $(compgen -W "{shells}" -- "$cur") )
            return 0
            ;;
    esac

    if [[ $COMP_CWORD -eq 1 ]]; then
        COMPREPLY=( $(compgen -W "{subcommands} --version --help" -- "$cur") )
        return 0
    fi

    if [[ "$cur" == -* ]]; then
        COMPREPLY=( $(compgen -W "{flags}" -- "$cur") )
        return 0
    fi
}}

complete -F _sdd_init_complete sdd-init sdd
"""


def _render_zsh() -> str:
    subcommands = " ".join(f"'{c}'" for c in _SUBCOMMANDS)
    ides = " ".join(f"'{v}'" for v in (*IDE_ORDER, "all"))
    mcps = " ".join(f"'{v}'" for v in (*MCP_ORDER, "all", "none"))
    app_types = " ".join(f"'{v}'" for v in APP_TYPE_ORDER)
    presets = " ".join(f"'{v}'" for v in PRESET_ORDER)
    shells = " ".join(f"'{v}'" for v in SUPPORTED_SHELLS)
    flags = " ".join(f"'{v}'" for v in _GLOBAL_FLAGS)
    return f"""#compdef sdd-init sdd
# Zsh completion for sdd-init / sdd
# Activar con: eval "$(sdd-init completion zsh)"
_sdd_init() {{
    local -a subcommands flags
    subcommands=({subcommands})
    flags=({flags})

    case "${{words[CURRENT-1]}}" in
        --ide) compadd -- {ides}; return ;;
        --mcp) compadd -- {mcps}; return ;;
        --type) compadd -- {app_types}; return ;;
        --preset) compadd -- {presets}; return ;;
        completion) compadd -- {shells}; return ;;
    esac

    if (( CURRENT == 2 )); then
        compadd -- $subcommands --version --help
        return
    fi

    if [[ "${{words[CURRENT]}}" == -* ]]; then
        compadd -- $flags
        return
    fi
    _files
}}

compdef _sdd_init sdd-init sdd
"""


def _render_powershell() -> str:
    subcommands = ", ".join(f"'{c}'" for c in _SUBCOMMANDS)
    ides = ", ".join(f"'{v}'" for v in (*IDE_ORDER, "all"))
    mcps = ", ".join(f"'{v}'" for v in (*MCP_ORDER, "all", "none"))
    app_types = ", ".join(f"'{v}'" for v in APP_TYPE_ORDER)
    presets = ", ".join(f"'{v}'" for v in PRESET_ORDER)
    shells = ", ".join(f"'{v}'" for v in SUPPORTED_SHELLS)
    flags = ", ".join(f"'{v}'" for v in _GLOBAL_FLAGS)
    return f"""# PowerShell completion for sdd-init / sdd
# Activar en tu perfil ($PROFILE): sdd-init completion powershell | Out-String | Invoke-Expression
$scriptBlock = {{
    param($wordToComplete, $commandAst, $cursorPosition)
    $elements = $commandAst.CommandElements
    $prev = if ($elements.Count -ge 2) {{ $elements[$elements.Count - 2].ToString() }} else {{ '' }}

    $candidates = switch ($prev) {{
        '--ide'      {{ @({ides}) }}
        '--mcp'      {{ @({mcps}) }}
        '--type'     {{ @({app_types}) }}
        '--preset'   {{ @({presets}) }}
        'completion' {{ @({shells}) }}
        default {{
            if ($elements.Count -le 2 -and -not $wordToComplete.StartsWith('-')) {{
                @({subcommands})
            }} else {{
                @({flags})
            }}
        }}
    }}

    $candidates | Where-Object {{ $_ -like "$wordToComplete*" }} | ForEach-Object {{
        [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
    }}
}}

Register-ArgumentCompleter -Native -CommandName @('sdd-init', 'sdd') -ScriptBlock $scriptBlock
"""


def render_shell_completion(shell: str) -> str:
    """Devuelve el script de autocompletado para `bash`, `zsh` o `powershell`."""
    key = shell.strip().lower()
    if key == "bash":
        return _render_bash()
    if key == "zsh":
        return _render_zsh()
    if key in {"powershell", "pwsh"}:
        return _render_powershell()

    valid = ", ".join(SUPPORTED_SHELLS)
    suggestion = format_suggestion(key, SUPPORTED_SHELLS)
    raise ValueError(
        f"Shell '{shell}' no soportado.{suggestion} Opciones válidas: {valid}."
    )
