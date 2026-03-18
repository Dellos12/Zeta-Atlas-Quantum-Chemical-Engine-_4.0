package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"fmt"
	"log"
	"net"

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

	db, _ := sql.Open("postgres", dbConnStr)
	defer db.Close()
	rdb := redis.NewClient(&redis.Options{Addr: redisAddr})

	// 1. Registro Inicial (Garante que o registro exista para o Update do Python)
	_, err := db.Exec("INSERT INTO simulations (molecule_id, name, status, current_step, created_at, updated_at) VALUES ($1, $2, 'pending', 'Iniciado via Go', NOW(), NOW()) ON CONFLICT (molecule_id) DO NOTHING",
		moleculeID, moleculeID)

	// 2. Inscrição no Canal de Sincronia
	pubsub := rdb.Subscribe(ctx, "hiperplano_sync")
	defer pubsub.Close()

	// 3. Disparo gRPC para o Python
	conn, _ := grpc.Dial(pythonAddr, grpc.WithTransportCredentials(insecure.NewCredentials()))
	defer conn.Close()
	client := pb.NewQuantumServiceClient(conn)
	_, err = client.EnviarSimulacao(ctx, in)
	if err != nil {
		return nil, err
	}

	// 4. MANOBRA ANTI-ECO: Filtragem por ID de Mensagem
	ch := pubsub.Channel()
	for msg := range ch {
		var payload map[string]interface{}
		json.Unmarshal([]byte(msg.Payload), &payload)

		// O Go só "acorda" se a mensagem for especificamente para o seu ID
		if payload["molecule_id"] == moleculeID {
			break
		}
	}

	// 5. Consulta Final ao Oráculo (Postgres)
	var name, status, zeta string
	db.QueryRow("SELECT name, status, (embedding_zeta)::text FROM simulations WHERE molecule_id = $1", moleculeID).Scan(&name, &status, &zeta)

	veredito := fmt.Sprintf("✅ [GO] %s | Zeta: %s | Sincronia: REDIS_SYNC_OK", name, zeta)
	return &pb.SimulacaoStatus{JobId: moleculeID, Status: veredito}, nil
}

func main() {
	lis, _ := net.Listen("tcp", ":9090")
	s := grpc.NewServer()
	pb.RegisterQuantumServiceServer(s, &server{})
	log.Println("⚡ [GO] Maestro Sincronizado (Redis) rodando na porta 9090...")
	s.Serve(lis)
}
