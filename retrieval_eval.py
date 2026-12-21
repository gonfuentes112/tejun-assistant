from pathlib import Path

from retrieval import load_chunks, search_chunks, search_chunks_weighted

CASES = [
    (
        "Webサービスを再起動する前後で、何を確認すればいい？",
        "server_restart.md",
    ),
    (
        "障害の原因を追うために、どんな記録を確認すればいい？",
        "log_check.md",
    ),
    (
        "消えてしまったデータをバックアップから戻すには？",
        "backup_restore.md",
    ),
    (
        "システムが応答しなくなったら、最初に何をすればいい？",
        "incident_first_response.md",
    ),
    (
        "サーバーの空き容量がほとんどない。どう対処する？",
        "disk_space_alert.md",
    ),
    (
        "設定を変えたあと、サービスが正常かどう確かめる？",
        "service_health_check.md",
    ),
    (
        "別のサーバーに接続できないとき、何を調べればいい？",
        "network_connectivity_check.md",
    ),
    (
        "Webサイトの安全な接続に使う証明書を更新するには？",
        "certificate_expiry.md",
    ),
    (
        "異動した人のシステム権限を変更したい。どう進める？",
        "user_account_request.md",
    ),
    (
        "本番作業でサービスの再起動が必要な場合、事前に何を決めて承認を取る？",
        "change_request.md",
    ),
]


def evaluate(search_function, chunks):
    top1_correct = 0
    top3_correct = 0

    for question, expected_file in CASES:
        results = search_function(question, chunks, top_k=3)
        returned_files = [result["file"] for result in results]

        if returned_files and returned_files[0] == expected_file:
            top1_correct += 1

        if expected_file in returned_files:
            top3_correct += 1

        if not returned_files or returned_files[0] != expected_file:
            print(f"\nFAILED: {question}")
            print(f"  Expected: {expected_file}")
            print(f"  Returned: {returned_files or '(no results)'}")

    total = len(CASES)

    print(f"\nTop-1 accuracy: {top1_correct}/{total} " f"({top1_correct / total:.0%})")
    print(f"Top-3 accuracy: {top3_correct}/{total} " f"({top3_correct / total:.0%})")


def main():
    chunks = load_chunks(Path("manuals"))

    print(f"Loaded {len(chunks)} chunks.")
    print("\n=== Simple bigram search ===")
    evaluate(search_chunks, chunks)

    print("\n=== Rarity-weighted bigram search ===")
    evaluate(search_chunks_weighted, chunks)


if __name__ == "__main__":
    main()
