@echo off

echo [1/2] A iniciar o Job do Pentaho (ETL)...
:: Mudar para a pasta do Pentaho
cd /D "C:\Users\eduar\Downloads\pdi-ce-11.0.0.0-237\data-integration"

:: Correr o Job (o comando 'call' garante que o script espera que o Pentaho acabe)
call kitchen.bat /file:"C:\Users\eduar\Desktop\TAD\pentaho\Main_Job.kjb" /level:Basic

echo [OK] Job do Pentaho Terminado!
echo -----------------------------------------------------

echo [2/2] A iniciar Modelos Preditivos (Python ML)...
:: Executar o script de Machine Learning
"C:\Users\eduar\AppData\Local\Programs\Python\Python310\python.exe" "C:\Users\eduar\Desktop\TAD\Energy-Market-Intelligence-Dashboard\predictiveModels.py"

echo [OK] Pipeline de Machine Learning Terminado!

:: O pause serve para poderes ver se houve erros antes da janela fechar
pause