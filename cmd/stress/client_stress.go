package main

import (
	"bufio"
	"context"
	"fmt"
	"log"
	"os"
	"sync"
	"time"

	pb "motor_quantico/proto"

	"google.golang.org/grpc"
	"google.golang.org/grpc/credentials/insecure"
)

func main() {
	// Conexão com o Maestro na porta 9090
	conn, err := grpc.Dial("localhost:9090", grpc.WithTransportCredentials(insecure.NewCredentials()))
	if err != nil {
		log.Fatalf("Falha ao conectar: %v", err)
	}
	defer conn.Close()
	client := pb.NewQuantumServiceClient(conn)

	// Caminho absoluto ou relativo à raiz do projeto
	file, err := os.Open("projeto_cadeias_aromaticas/data/bronze/lote_50_smiles.txt")
	if err != nil {
		log.Fatalf("Erro ao abrir lote: %v", err)
	}
	defer file.Close()

	var wg sync.WaitGroup
	scanner := bufio.NewScanner(file)
	count := 0
	startTime := time.Now()

	fmt.Println("🚀 [FASE 3 - BIG DATA] Iniciando rajada de 50 moléculas...")

	for scanner.Scan() {
		smiles := scanner.Text()
		if smiles == "" || smiles[0] == '#' {
			continue
		}

		count++
		wg.Add(1)

		// Disparo Concorrente
		go func(id int, s string) {
			defer wg.Done()
			reqID := fmt.Sprintf("BATCH_%02d", id)

			// MANOBRA: Timeout estendido para resiliência de carga
			ctx, cancel := context.WithTimeout(context.Background(), 300*time.Second)
			defer cancel()

			res, err := client.EnviarSimulacao(ctx, &pb.MoleculaInput{
				MoleculeId: reqID,
				Smiles:     s,
				EscalaX:    0.05,
			})

			if err != nil {
				log.Printf("❌ [%s] Falhou: %v", reqID, err)
			} else {
				log.Printf("🎯 [%s] Veredito: %s", reqID, res.Status)
			}
		}(count, smiles)

		// Pequeno delay de 50ms entre disparos para não "atropelar" o Buffer do SO
		time.Sleep(50 * time.Millisecond)
	}

	wg.Wait()
	duration := time.Since(startTime)
	fmt.Printf("\n✨ [FINALIZADO] %d moléculas em %v (%.2f mol/s)\n", count, duration, float64(count)/duration.Seconds())
}
