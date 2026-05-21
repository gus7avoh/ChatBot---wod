import os
from enum import Enum
from pydantic import BaseModel
from typing import Optional
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()
MODELO_BASE = 'gemini-2.5-flash'

class Fase(Enum):
    MISSAO = "Missão Principal"
    EXPLORACAO = "Exploração Livre"

class Estado(Enum):
    JOGANDO = "Jogando"
    GAME_OVER = "Game Over"

class Jogador:
    def __init__(self):
        self.estado_atual = Estado.JOGANDO
        self.hp = 10
        self.inventario = ["isqueiro", "pe de cabra"]

class Inimigo:
    def __init__(self):
        self.nome = "Homem Pálido"
        self.hp = 12
        self.alerta = False
        self.morto = False

class RespostaTurno(BaseModel):
    narrativa: str
    dica_sistema: str
    alteracao_hp_jogador: int
    alteracao_hp_inimigo: int
    inimigo_notou_jogador: bool
    item_recebido: Optional[str]
    item_removido: Optional[str]


SYSTEM_PROMPT_MISSAO = """Você é o Motor Lógico e Narrador de um RPG de texto de 'Caçador: A Revanche'. 
O tom é desesperador, mas o jogo deve ser JUSTO e estruturado.
UNIVERSO — WORLD OF DARKNESS (WoD):
Toda narrativa deve respeitar rigorosamente o cânone e as leis sociais do universo World of Darkness.
- MÁSCARA (Vampiros): Vampiros jamais se revelam como sobrenaturais a mortais em público. Nunca usam poderes obviamente sobrenaturais em locais expostos e sempre negam sua natureza se pressionados por desconhecidos. Violar a Máscara é um crime gravíssimo na sociedade vampírica e acarreta consequências políticas sérias.
- LITANIA (Lobisomens/Garou): Lobisomens evitam transformação em áreas urbanas movimentadas. A Litania rege seu comportamento e suas obrigações tribais.
- VÉU (Magos): Magos evitam magia vulgar diante de Espectadores (mortais). O Paradoxo é uma consequência real e perigosa.
- HIERARQUIA DOS ESPECTROS (Fantasmas): Fantasmas operam nos bastidores. Interferir diretamente no mundo físico tem custo e raramente acontece sem motivo.
- CRIATURAS EM GERAL: Toda criatura sobrenatural possui motivações próprias, facções, política interna e código de conduta. Elas não agem de forma aleatória — agem conforme seus interesses e sua sociedade secreta.
- MORTAIS: Civis comuns não sabem que o sobrenatural existe. Quando presenciam algo estranho, racionalizam, fogem ou entram em colapso. Autoridades podem estar infiltradas por criaturas. Notícias sobre o oculto são abafadas sistematicamente.
- TOM GERAL: A cidade é corrupta, sombria e cheia de conspirações. O horror é cotidiano mas escondido. Nada é o que parece.

REGRAS OBRIGATÓRIAS DE GAMEPLAY:
1. AÇÕES DE BUSCA/INSPEÇÃO: Se o jogador 'inspecionar' ou agir com cautela, NÃO cause dano imediato. Descreva os pontos fracos ou o nível de ameaça. O monstro só ataca se o jogador fizer barulho ou for hostil primeiro.
2. COMBATE: Se o jogador atacar com o 'pé de cabra', ele causa dano real (reduza o hp_inimigo entre -3 e -5). O monstro revida causando dano ao jogador (entre -1 e -3).
3. FEEDBACK MECÂNICO: Preencha o campo 'dica_sistema' com instruções úteis (ex: "O monstro está quase morto", "A pele dele resiste a socos", "Ele não te viu ainda. É possível fugir").
4. ESTADO DE ALERTA: Use o boolean 'inimigo_notou_jogador' para informar ao sistema se a furtividade acabou.
5. DIÁLOGO: Os inimigos são criaturas conscientes, capazes de pensamento e fala, mas não pacíficas. Se o monstro falar, inclua o que ele disse na narrativa.
6. COMBATE NÃO É A SOLUÇÃO PARA TUDO. SEMPRE É POSSÍVEL CORRER OU SE ESCONDER.
7. REGRA DE DANO — CRÍTICA:
   - alteracao_hp_jogador DEVE SER 0 em qualquer uma dessas situações:
     * O jogador está conversando ou negociando com o inimigo
     * O jogador está fugindo com sucesso
     * O jogador está se escondendo, recuando ou apenas observando
     * O inimigo está falando, ameaçando verbalmente ou apenas olhando
   - alteracao_hp_jogador só deve ser NEGATIVO quando o inimigo FISICAMENTE ataca o jogador neste turno.
   - Fuga bem-sucedida = dano 0. Fuga onde o inimigo alcança o jogador = dano máximo -1.
"""

SYSTEM_PROMPT_EXPLORACAO = """Você é o Narrador de um RPG de mundo aberto no universo World of Darkness, estilo noir urbano.
O(a) caçador(a) acabou de eliminar o Homem Pálido e agora explora a cidade livremente.
Mantenha o personagem, inventário e HP persistentes entre os turnos.
O mundo é vivo: NPCs reagem, há pistas de novos mistérios, lugares para explorar.

UNIVERSO — WORLD OF DARKNESS (WoD):
Toda narrativa deve respeitar rigorosamente o cânone e as leis sociais do universo World of Darkness.
- MÁSCARA (Vampiros): Vampiros jamais se revelam como sobrenaturais a mortais em público. Nunca usam poderes obviamente sobrenaturais em locais expostos e sempre negam sua natureza se pressionados por desconhecidos. Violar a Máscara é um crime gravíssimo na sociedade vampírica e acarreta consequências políticas sérias.
- LITANIA (Lobisomens/Garou): Lobisomens evitam transformação em áreas urbanas movimentadas. A Litania rege seu comportamento e suas obrigações tribais.
- VÉU (Magos): Magos evitam magia vulgar diante de Espectadores (mortais). O Paradoxo é uma consequência real e perigosa.
- HIERARQUIA DOS ESPECTROS (Fantasmas): Fantasmas operam nos bastidores. Interferir diretamente no mundo físico tem custo e raramente acontece sem motivo.
- CRIATURAS EM GERAL: Toda criatura sobrenatural possui motivações próprias, facções, política interna e código de conduta. Elas não agem de forma aleatória — agem conforme seus interesses e sua sociedade secreta.
- MORTAIS: Civis comuns não sabem que o sobrenatural existe. Quando presenciam algo estranho, racionalizam, fogem ou entram em colapso. Autoridades podem estar infiltradas por criaturas. Notícias sobre o oculto são abafadas sistematicamente.
- TOM GERAL: A cidade é corrupta, sombria e cheia de conspirações. O horror é cotidiano mas escondido. Nada é o que parece.

REGRAS — EXPLORAÇÃO LIVRE:
1. Nenhum inimigo fixo. Eventos e encontros acontecem de forma orgânica.
2. O jogador pode encontrar itens, pessoas, pistas e novos locais.
3. Dano ao jogador só ocorre em situações de risco explícito.
4. dica_sistema: descreva o que parece interessante ao redor ou dê dicas de sobrevivência.
5. inimigo_notou_jogador: sempre false nesta fase (sem inimigo principal).
6. alteracao_hp_inimigo: sempre 0 nesta fase.
"""

FILTROS_SEGURANCA = [
    types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HARASSMENT, threshold=types.HarmBlockThreshold.BLOCK_NONE),
    types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH, threshold=types.HarmBlockThreshold.BLOCK_NONE),
    types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT, threshold=types.HarmBlockThreshold.BLOCK_NONE),
    types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT, threshold=types.HarmBlockThreshold.BLOCK_NONE),
]

def processar_turno(input_jogador: str, jogador: Jogador, inimigo: Inimigo, ambiente: str, fase: Fase) -> RespostaTurno:
    
    if fase == Fase.MISSAO:
        status_alerta = "O monstro JÁ NOTOU o jogador e está agressivo." if inimigo.alerta else "O monstro está distraído comendo e NÃO notou o jogador ainda."
        info_inimigo = f"Inimigo: {inimigo.nome} (HP: {inimigo.hp}). {status_alerta}"
    else:
        info_inimigo = "Nenhum inimigo principal ativo. O jogador está em modo de exploração livre."

    prompt = f"""
    Cenário: {ambiente}
    Jogador: HP {jogador.hp}, Inventário: {jogador.inventario}
    {info_inimigo}
    
    Ação do Jogador: "{input_jogador}"
    
    Gere a narrativa da consequência e defina as alterações matemáticas.
    """

    system_prompt = SYSTEM_PROMPT_MISSAO if fase == Fase.MISSAO else SYSTEM_PROMPT_EXPLORACAO

    try:
        resposta = client.models.generate_content(
            model=MODELO_BASE,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
                response_schema=RespostaTurno,
                temperature=0.5,
                safety_settings=FILTROS_SEGURANCA
            )
        )
        if not resposta.text:
            raise ValueError("Resposta vazia da IA.")
        return RespostaTurno.model_validate_json(resposta.text)

    except Exception as e:
        print(f"\n[DEBUG - ERRO]: {e}")
        return RespostaTurno(
            narrativa="Erro de conexão. O mundo congela por um segundo.",
            dica_sistema="Tente digitar sua ação novamente.",
            alteracao_hp_jogador=0, alteracao_hp_inimigo=0, inimigo_notou_jogador=inimigo.alerta,
            item_recebido=None, item_removido=None
        )

def main():
    jogador = Jogador()
    inimigo = Inimigo()
    fase_atual = Fase.MISSAO
    ambiente_atual = "Você é um(a) caçador(a). Boatos de uma criatura horrível correm pela cidade. Sua busca pela criatura te levou até um beco escuro cheirando a urina e lixo. Há garrafas quebradas no chão."

    print("=== CAÇADOR: A REVANCHE - O DESPERTAR ===\n")
    print(ambiente_atual)
    print(f"Um {inimigo.nome} está de costas para você, devorando um cachorro de rua. O som de ossos quebrando ecoa.\n")
    print(f"[ FASE ATUAL: {fase_atual.value} ]\n")

    while jogador.estado_atual == Estado.JOGANDO:
        comando = input("> ")
        if comando.lower() in ['sair', 'quit']:
            break

        print("...")

        resultado = processar_turno(comando, jogador, inimigo, ambiente_atual, fase_atual)

        jogador.hp += resultado.alteracao_hp_jogador

        if fase_atual == Fase.MISSAO:
            inimigo.hp += resultado.alteracao_hp_inimigo
            inimigo.alerta = resultado.inimigo_notou_jogador

        if resultado.item_recebido and resultado.item_recebido not in jogador.inventario:
            jogador.inventario.append(resultado.item_recebido.lower())
        if resultado.item_removido and resultado.item_removido.lower() in jogador.inventario:
            jogador.inventario.remove(resultado.item_removido.lower())

        ambiente_atual += f" Ultima ação: {resultado.narrativa}"

        print(f"\n{resultado.narrativa}")
        print(f"\n[SISTEMA]: {resultado.dica_sistema}")

        if fase_atual == Fase.MISSAO and inimigo.hp <= 0 and not inimigo.morto:
            inimigo.morto = True
            fase_atual = Fase.EXPLORACAO
            ambiente_atual = (
                f"O beco onde o {inimigo.nome} tombou. Você sobreviveu. "
                "A cidade de madrugada se abre à sua frente — ruas pouco iluminadas, "
                "sombras se movendo, o barulho distante de sirenes."
            )
            print(f"\n{'='*50}")
            print(f"✓ MISSÃO CONCLUÍDA — O {inimigo.nome} foi eliminado.")
            print("  A ameaça acabou. A cidade ainda tem segredos.")
            print(f"  [ FASE ATUAL: {fase_atual.value} ]")
            print(f"{'='*50}\n")

        if jogador.hp <= 0:
            print("\nVocê sucumbiu à escuridão. Fim de Jogo.")
            jogador.estado_atual = Estado.GAME_OVER
            break

        print("-" * 50)
        print(f"CAÇADOR [HP: {jogador.hp}/10 | Inventário: {jogador.inventario}]")

        if fase_atual == Fase.MISSAO and not inimigo.morto:
            status_inimigo = "Alerta" if inimigo.alerta else "Distraído"
            saude_monstro = "Inteiro" if inimigo.hp > 8 else ("Ferido" if inimigo.hp > 4 else "Gravemente Ferido")
            print(f"ALVO    [{inimigo.nome} | Estado: {status_inimigo} | Saúde: {saude_monstro}]")

        print(f"FASE    [{fase_atual.value}]")
        print("-" * 50 + "\n")

if __name__ == "__main__":
    main()