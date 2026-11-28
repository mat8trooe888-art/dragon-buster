import os, subprocess, re, time
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich import print as rprint

console = Console()
SERVERS = {
    "🇪🇺 Frankfurt (CS2)": "frankfurt.valve.net",
    "🇪🇺 Stockholm (CS2)": "stockholm.valve.net",
    "🇪🇺 Vienna (CS2)": "vienna.valve.net",
    "🇪🇺 Warsaw (CS2)": "warsaw.valve.net",
    "🌍 Google DNS": "8.8.8.8",
    "🌍 Cloudflare": "1.1.1.1",
    "🇷🇺 Yandex": "77.88.8.8",
}

def ping_host(host, count=4):
    try:
        result = subprocess.run(f"ping -c {count} -W 2 {host}", shell=True, capture_output=True, text=True)
        matches = re.findall(r'time=(\d+(?:\.\d+)?)\s*ms', result.stdout)
        if matches: return sum(float(m) for m in matches) / len(matches)
        return None
    except: return None

def scan_servers():
    console.clear()
    rprint(Panel.fit("🐉 [bold cyan]DRAGON BUSTER[/bold cyan] 🐉\nСканирование задержек...", border_style="cyan"))
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Сервер", style="cyan", width=25)
    table.add_column("Пинг", justify="right")
    table.add_column("Статус", justify="center")
    results = {}
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
        task = progress.add_task("Измерение...", total=len(SERVERS))
        for name, host in SERVERS.items():
            progress.update(task, description=f"Пингуем {name}...")
            ping_val = ping_host(host)
            results[name] = ping_val
            if ping_val is None: status, ping_str = "[red]❌ Нет[/red]", "—"
            elif ping_val < 50: status, ping_str = "[green]✅ Отлично[/green]", f"[green]{ping_val:.0f} мс[/green]"
            elif ping_val < 100: status, ping_str = "[yellow]⚠️ Норм[/yellow]", f"[yellow]{ping_val:.0f} мс[/yellow]"
            else: status, ping_str = "[red]🔥 Высокий[/red]", f"[red]{ping_val:.0f} мс[/red]"
            table.add_row(name, ping_str, status)
            progress.advance(task)
            time.sleep(0.1)
    console.print(table)
    valid = {k: v for k, v in results.items() if v is not None}
    if valid:
        best = min(valid, key=valid.get)
        rprint(f"\n[bold green]🏆 Лучший: {best} ({valid[best]:.0f} мс)[/bold green]")
    input("\nНажми Enter для возврата...")

def network_info():
    console.clear()
    rprint(Panel.fit("🐉 [bold cyan]DRAGON BUSTER[/bold cyan] 🐉\nИнформация о сети", border_style="cyan"))
    ip_res = subprocess.run("ip addr show wlan0 | grep 'inet '", shell=True, capture_output=True, text=True)
    local_ip = re.search(r'inet (\d+\.\d+\.\d+\.\d+)', ip_res.stdout).group(1) if ip_res.stdout else "Не найдено"
    ext_res = subprocess.run("curl -s https://api.ipify.org", shell=True, capture_output=True, text=True)
    ext_ip = ext_res.stdout.strip() or "Не удалось определить"
    table = Table(show_header=False, box=None)
    table.add_row("[bold cyan]📱 Локальный IP:[/bold cyan]", f"[white]{local_ip}[/white]")
    table.add_row("[bold cyan]🌍 Внешний IP:[/bold cyan]", f"[white]{ext_ip}[/white]")
    table.add_row("[bold cyan]🔒 Root:[/bold cyan]", "[green]Да[/green]" if os.geteuid() == 0 else "[yellow]Нет[/yellow]")
    console.print(table)
    input("\nНажми Enter для возврата...")

def main_menu():
    while True:
        console.clear()
        rprint(Panel.fit("[bold cyan]🐉 DRAGON BUSTER v1.0[/bold cyan]\nОптимизатор сети для геймеров", border_style="cyan"))
        rprint("\n[bold]Меню:[/bold]\n  [green]1.[/green] ⚡ Сканировать серверы\n  [green]2.[/green] 📱 Информация о сети\n  [green]3.[/green] 🚪 Выход")
        choice = input("\n👉 Выбери (1-3): ").strip()
        if choice == '1': scan_servers()
        elif choice == '2': network_info()
        elif choice == '3': rprint("\n[bold green]🐉 Dragon Buster завершает работу. Удачи![/bold green]\n"); break
        else: rprint("\n[bold red]❌ Неверный выбор.[/bold red]\n"); time.sleep(1)

if __name__ == "__main__":
    main_menu()
