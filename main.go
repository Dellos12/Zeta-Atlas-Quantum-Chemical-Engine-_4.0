package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"fmt"
	"log"
	"net"
	"time"

	// Drivers essenciais

	pb "motor_quantico/proto"

	_ "github.com/lib/pq"
	"github.com/redis/go-redis/v9"
	"google.golang.org/grpc"
	"google.golang.org/grpc/credentials/insecure"
)

const (
	pythonAddr = "localhost:50051"
	dbConnStr  = "host=localhost port=5432 user=postgres password=senha_quanti_ca dbname=motor_quantico_development sslmode=disable"
	redisAddr  = "localhost:6379"
)

type server struct {
	pb.UnimplementedQuantumServiceServer
}

func (s *server) EnviarSimulacao(ctx context.Context, in *pb.MoleculaInput) (*pb.SimulacaoStatus, error) {
	moleculeID := in.GetMoleculeId()
	log.Printf("🚀 [GO] Recebida interrogação para: %s", moleculeID)

	// 1. Abertura do Banco e Redis
	db, _ := sql.Open("postgres", dbConnStr)
	defer db.Close()
	rdb := redis.NewClient(&redis.Options{
		Addr: "localhost:6379",
	})

	// 2. REGISTRO INICIAL (O Nascimento no Postgres)
	// Criamos como 'pending' para o Rails/Dashboard já enxergar a intenção
	_, err := db.Exec("INSERT INTO simulations (molecule_id, name, status, current_step, created_at, updated_at) VALUES ($1, $2, 'pending', 'Iniciado via Go', NOW(), NOW()) ON CONFLICT (molecule_id) DO NOTHING",
		moleculeID, moleculeID)
	if err != nil {
		log.Printf("⚠️ Erro no registro inicial: %v", err)
	}

	// 3. PREPARAR A ESCUTA (Ouvindo o canal do Hiperplano)
	pubsub := rdb.Subscribe(ctx, "hiperplano_sync")
	defer pubsub.Close()

	// 4. DISPARO PARA A CÉLULA IA (PYTHON)
	conn, _ := grpc.Dial(pythonAddr, grpc.WithTransportCredentials(insecure.NewCredentials()))
	defer conn.Close()
	client := pb.NewQuantumServiceClient(conn)

	log.Println("🧪 [GO] Despachando para Python (Experts 0-7)...")
	_, err = client.EnviarSimulacao(ctx, in)
	if err != nil {
		return nil, fmt.Errorf("falha no Python: %v", err)
	}

	// 5. MANOBRA DE BLOQUEIO: Esperando o Redis avisar que o Python acabou
	log.Println("🔭 [GO] Aguardando sinal de conclusão do Redis (Sem Sleep)...")

	// Timeout de 60 segundos (ajuste se o SentenceTransformer for muito lento)
	ch := pubsub.Channel()
	select {
	case msg := <-ch:
		var payload map[string]interface{}
		json.Unmarshal([]byte(msg.Payload), &payload)
		log.Printf("📡 [GO] Sinal captado! Molécula %v consolidada.", payload["molecule_id"])
	case <-time.After(60 * time.Second):
		return &pb.SimulacaoStatus{JobId: moleculeID, Status: "❌ Timeout: A onda de 7 passos demorou demais."}, nil
	}

	// 6. CONSULTA FINAL AO ORÁCULO (Postgres)
	// Agora o dado COM CERTEZA está lá com o Zeta e o LogP reais
	var name, status, zeta string
	err = db.QueryRow("SELECT name, status, (embedding_zeta)::text FROM simulations WHERE molecule_id = $1", moleculeID).Scan(&name, &status, &zeta)

	veredito := fmt.Sprintf("✅ [GO] %s | Zeta: %s | Sincronia: REDIS_SYNC_OK", name, zeta)
	log.Printf("🎯 [GO] Ciclo Completo: %s", veredito)

	return &pb.SimulacaoStatus{JobId: moleculeID, Status: veredito}, nil
}

func main() {
	lis, _ := net.Listen("tcp", ":9090")
	s := grpc.NewServer()
	pb.RegisterQuantumServiceServer(s, &server{})
	log.Println("⚡ [GO] Maestro Sincronizado (Redis) rodando na porta 9090...")
	s.Serve(lis)
}
