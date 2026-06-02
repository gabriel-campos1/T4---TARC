from nornir.core.task import Task, Result
from fabric import Connection
from nornir_jinja2.plugins.tasks import template_file

def fabric_cmd(task: Task, cmd: str) -> Result:
    """
    Executa um comando via SSH usando Fabric para um host do Nornir.
    """
    host = task.host
    
    # O SimpleInventory puxará o username/password automaticamente do groups.yaml ou defaults.yaml
    print(f"--> Tentando conectar em {task.host.name} | Usuário: {host.username} | Senha: {host.password}")

    conn = Connection(
        host=host.hostname,
        user=host.username,
        port=host.port,
        connect_kwargs={
            "password": host.password,
            "look_for_keys": False,  # Ignora chaves do seu Windows
            "allow_agent": False     # Ignora o agente SSH do Windows
        },
    )

    # hide=True evita poluir stdout com logs brutos do Fabric
    result = conn.run(cmd, hide=True)

    return Result(
        host=task.host,
        result=result.stdout.strip()
    )


def deploy_frr_bgp(task: Task) -> Result:
    """
    Renderiza o template Jinja2 com as variáveis do hosts.yaml 
    e aplica as configurações no FRR via Fabric.
    """
    # 1. O Nornir lê o arquivo .j2 na pasta 'templates'
    # O '**task.host.data' desempacota o asn, router_id, neighbors, etc. direto para o Jinja2
    template_renderizado = task.run(
        task=template_file,
        template="bgp.j2",
        path="./utils/templates",
        **task.host.data
    )
    
    # O resultado do passo anterior é o comando gigante em string pronto
    comando_final = template_renderizado.result

    # 2. Passamos essa string de comando para a sua task do Fabric executar
    return task.run(
        name="Aplicando comando vtysh via Fabric",
        task=fabric_cmd,
        cmd=comando_final
    )