from nornir import InitNornir
from tasks.deploy import deploy_frr_bgp 
from nornir_utils.plugins.functions import print_result

def main():
    # Inicializa o Nornir lendo o arquivo de configuração global
    nr = InitNornir(config_file="config.yaml")
    
    # Dispara a tarefa em paralelo para r1, r2, r3 e r4
    resultado_final = nr.run(task=deploy_frr_bgp)
    
    # Exibe de forma bonita no terminal o que aconteceu em cada roteador
    print_result(resultado_final)

if __name__ == "__main__":
    main()