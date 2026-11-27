import os
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
import laya
from train_director_laya import LoopDecisionDataset, MicroIRLoopDirectorDirectorForTypedDecisions, MODEL_DIR, TRAIN_FILE, TEST_FILE

def calibrate_temperature():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    head_path = os.path.join(MODEL_DIR, "director_head.pt")
    
    print(f"[*] Initializing Post-Hoc Temperature Calibration on: {device}")
    agent = laya.load("convaiinnovations/laya", subfolder="typed-decisions")
    encoder = agent.model.encoder
    hidden_size = encoder.config.hidden_size
    
    model = MicroIRLoopDirectorDirectorForTypedDecisions(encoder, hidden_size, num_classes=6).to(device)
    ckpt = torch.load(head_path, map_location=device)
    model.head.load_state_dict(ckpt["head"])
    enc_state = model.encoder.state_dict()
    enc_state.update(ckpt["encoder"])
    model.encoder.load_state_dict(enc_state)
    model.eval()

    ds1 = LoopDecisionDataset(TRAIN_FILE, agent.tok, max_len=192)
    ds2 = LoopDecisionDataset(TEST_FILE, agent.tok, max_len=192)
    from torch.utils.data import ConcatDataset
    full_ds = ConcatDataset([ds1, ds2])
    val_loader = DataLoader(full_ds, batch_size=16, shuffle=False)
    print(f"[*] Total Samples for Calibration: {len(full_ds)}")

    logits_list, labels_list = [], []
    with torch.no_grad():
        for batch in val_loader:
            b_ids = batch["input_ids"].to(device)
            b_mask = batch["attention_mask"].to(device)
            logits_list.append(model(b_ids, b_mask))
            labels_list.append(batch["label"].to(device))
            
    logits = torch.cat(logits_list, dim=0)
    labels = torch.cat(labels_list, dim=0)

    # Learn single temperature parameter via L-BFGS (matching MicroIRLoopDirector RLCD calibration)
    log_temp = torch.zeros(1, device=device, requires_grad=True)
    optimizer = torch.optim.LBFGS([log_temp], lr=0.05, max_iter=100)
    criterion = nn.CrossEntropyLoss()

    def closure():
        optimizer.zero_grad()
        loss = criterion(logits / log_temp.exp(), labels)
        loss.backward()
        return loss

    optimizer.step(closure)
    temp = float(log_temp.exp().item())
    print(f"[*] Optimal Post-Hoc Temperature T: {temp:.4f}")

    ckpt["temperature"] = temp
    torch.save(ckpt, head_path)
    print(f"[+] Saved calibrated temperature T={temp:.4f} into checkpoint: {head_path}")

if __name__ == "__main__":
    calibrate_temperature()
