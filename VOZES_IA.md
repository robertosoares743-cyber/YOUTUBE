# Vozes de IA gratuitas para narração — análise do Mestre

2026-12-28. Critério: grátis de verdade, pt-BR bom, baixar e usar na automação
sem mensalidade — e licença que não ameace a monetização.

## Ranking

1. **Kokoro-82M (reserva aprovada; a voz em uso é a Piper faber, ver o fim do arquivo)** — Apache-2.0 (código e pesos),
   uso comercial liberado, roda em CPU, sem limite. Vozes pt-BR: `pm_alex` e
   `pm_santa` (masculinas), `pf_dora` (feminina). Qualidade boa e ritmo
   regular. Não está em uso: só entra com decisão nova do Matheus.
2. **Azure Speech, camada gratuita (oficial Microsoft)** — vozes neurais
   pt-BR (Francisca, Antonio, Thalita), 0,5 milhão de caracteres/mês grátis,
   uso comercial pelos termos. É a rota oficial das vozes que todo mundo
   conhece dos vídeos virais.
3. **Gemini TTS (AI Studio)** — qualidade boa, vozes expressivas, cota
   gratuita diária pequena por conta; serve para peças-chave, não para volume.
4. **Piper (local, offline) — em uso, com a voz faber, por decisão do Matheus.**
   Rápido e sem limite; a licença é por voz (conferir o dataset de cada voz
   antes de uso comercial). Amostra gerada: voz faber.
5. **edge-tts — só rascunho.** É o atalho não oficial para as vozes da
   Microsoft que aparece em todo tutorial; sem termos de uso comercial.
   Não usar em vídeo monetizado: trocar pela rota oficial Azure.

## Fora da lista

- ElevenLabs grátis: sem licença comercial (só plano pago).
- XTTS-v2 e F5-TTS: licença não comercial.
- Clonar voz de pessoa real sem consentimento: proibido nos projetos.
- Voz de TikTok/CapCut embutida: presa à plataforma e aos termos dela.

## Regras de uso nos projetos

- Uma voz fixa por canal/conta (identidade), variação de ritmo e pausa por
  roteiro; nunca a mesma leitura robótica em molde.
- Roteiro escrito para ser falado: frases curtas, números por extenso quando
  a leitura tropeça, pausa marcada antes do número/virada.
- Divulgar uso de IA quando a plataforma pedir; voz sintética não finge ser
  pessoa real nem especialista.
- Registrar no pacote de cada vídeo: motor, voz e licença.

## Voz padrão decidida pelo Matheus (2026-12-28)

**Piper, voz `pt_BR-faber-medium`** é a voz padrão de narração deste projeto,
decidida pelo Matheus após ouvir a amostra gerada pelo Mestre. Toda narração
nova usa esta voz, com variação de ritmo e pausa por roteiro. Troca de voz só
com decisão nova do Matheus registrada no `MESTRE.md`. Antes do primeiro uso
comercial em escala, registrar no pacote a licença do dataset da voz faber.

### Aplicado no sistema (Claude Code, 28/12/2026)

- `config.yaml`: `voz.provedor: piper`, `piper_voz: pt_BR-faber-medium`. O agente de voz (`a07_voz.py`) baixa a voz
  do endereço oficial e narra com ela. A Supertonic F2, usada até 28/12, saiu de uso.
- **Licença da voz faber: CC0 (domínio público)**, lida em 28/12/2026 no `MODEL_CARD` oficial
  (huggingface.co/rhasspy/piper-voices, pt/pt_BR/faber/medium). O programa Piper é GPL-3: o canal só o executa, não
  o redistribui. Anotado em `LICENCAS.md` e em cada pacote (`peca.json` e `roteiro.md`: motor, voz e licença).
- Inglês (`INTERNACIONAL.md`): `en_US-joe-medium`, também CC0. **Não usar** `en_US-ryan` nem as vozes `hfc_*`:
  são de uso não comercial. Voz fora de `a07_voz.LICENCAS` é recusada pelo sistema.
- Pronúncia: palavra estrangeira só passa se estiver em `pronuncia.yaml`, com a grafia que a voz lê certo.
